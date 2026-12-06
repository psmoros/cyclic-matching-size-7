#!/usr/bin/env python3
"""Lens kn3-cert (run 2026-12-02-1638): SECOND ENCODING of the n = 3 case CNFs of k-DSMI-CYC, written from the model
definition (BRIEF.md section 1(b)) and the statement of reduction R3 only; it shares no code with kkernel.py,
kk_tops.py, kcegar*.py.

Model. k types 0..k-1, n = 3 agents per type; agent (t,i) has a strict list over a subset of type t+1 (mod k).
A family is a k-tuple q = (q_0..q_{k-1}) (q_t = agent index of type t); it is acceptable if every (t,q_t) lists
(t+1,q_{t+1}). A matching is a set of agent-disjoint acceptable families. q blocks mu if q is acceptable and every
member (t,q_t) strictly prefers q_{t+1} to its partner in mu (an unmatched member prefers every listed agent).

Variables (different scheme from kkernel: one-hot POSITIONS instead of pairwise order variables):
  A[t,i,j]    : (t,i) lists (t+1,j)
  X[t,i,j,p]  : (t,i) has (t+1,j) at position p (p = 0 is the best); listed entries occupy positions 0..len-1
  G[t,i,j,h]  : (t,i) lists j and strictly prefers j to h (h unlisted, or h at a later position)
  Q[q,part]   : family q blocks every matching in which q's members have the partner tuple part (None = unmatched)
Case units (R3 normal forms):
  c2 : agents 0,1 of each type: top of (t,i) is i for t < k-1 and 1-i for t = k-1 (one 2k-cycle); the third agents
       (index 2) are free, with one clause: they are not a top family (some (t,2) does not have (t+1,2) at position 0).
  3k : every agent: top of (t,i) is i for t < k-1 and (i+1) mod 3 for t = k-1 (one 3k-cycle).
CEGAR: outer SAT (CaDiCaL 1.9.5) over instances; inner: my own exhaustive enumeration of all matchings of the
decoded instance with a direct weak-stability test; for up to M weakly stable matchings mu found add the cut
   OR_{f in mu, t} -A[t,f_t,f_{t+1}]  OR  OR_{q} Q[q, part_mu(q)]
over every family q none of whose members is matched to its q-successor in mu, with Q[q,part] -> (for each t)
G[t,q_t,q_{t+1},part_t] (or A[t,q_t,q_{t+1}] when part_t is None).  Outer UNSAT: no instance in the normal form
without a weakly stable matching.  Inner finds none stable: FOUND (instance printed and written with --out).
--path: the cut's second part is written as reachability instead of one Q per family: for each start agent (0,i0),
R[t,i0,j] -> OR_i P[t,i0,i,j], P -> R[t-1,i0,i], P -> arc(t-1,i,j), where arc is A (unmatched member) or
G[..,partner] (partner != j); the cut is OR -A(mu) OR OR_i0 R[k,i0,i0] (walk closed at (0,i0)).
usage: enc2.py K CASE [--path] [--multi M] [--seed S] [--stream FILE --dump FILE] [--out FILE.ksm] [--maxit N]
"""
import sys, itertools, random, time
from pysat.solvers import Solver


def main():
    a = sys.argv[1:]
    k, case = int(a[0]), a[1]
    assert case in ('c2', '3k')
    n = 3
    opt = lambda name, d: (a[a.index(name) + 1] if name in a else d)
    M = int(opt('--multi', '8'))
    PATH = '--path' in a
    MEMCAP = int(opt('--memcap', '0'))   # MB, stop with ENC2_MEMCAP (macOS ru_maxrss is in bytes)
    rng = random.Random(int(opt('--seed', '1')))
    maxit = int(opt('--maxit', str(10 ** 9)))
    stream = opt('--stream', None)
    dump = opt('--dump', None)
    outf = opt('--out', None)
    import gzip, hashlib, os
    sfh = ((gzip.open(stream, 'wt', compresslevel=1) if stream.endswith('.gz') else open(stream, 'w')) if stream else None)
    nv = [0]
    ncl = [0]

    def var():
        nv[0] += 1
        return nv[0]
    sv = Solver(name='cadical195')

    def cl(c):
        ncl[0] += 1
        if sfh:
            sfh.write(' '.join(map(str, c)) + ' 0\n')
        sv.add_clause(c)
    T, I, P = range(k), range(n), range(n)
    A = {(t, i, j): var() for t in T for i in I for j in I}
    X = {(t, i, j, p): var() for t in T for i in I for j in I for p in P}
    G = {(t, i, j, h): var() for t in T for i in I for j in I for h in I if h != j}
    for t in T:
        for i in I:
            for j in I:
                cl([-A[t, i, j]] + [X[t, i, j, p] for p in P])
                for p in P:
                    cl([-X[t, i, j, p], A[t, i, j]])
                for p, p2 in itertools.combinations(P, 2):
                    cl([-X[t, i, j, p], -X[t, i, j, p2]])
            for p in P:
                for j, j2 in itertools.combinations(I, 2):
                    cl([-X[t, i, j, p], -X[t, i, j2, p]])
            for p in range(1, n):
                for j in I:
                    cl([-X[t, i, j, p]] + [X[t, i, j2, p - 1] for j2 in I])
            for j in I:
                for h in I:
                    if h == j:
                        continue
                    g = G[t, i, j, h]
                    cl([-g, A[t, i, j]])
                    for p in P:
                        for p2 in P:
                            if p >= p2:
                                cl([-g, -X[t, i, j, p], -X[t, i, h, p2]])
                    # reverse direction (not needed for soundness; helps propagation)
                    cl([-A[t, i, j], A[t, i, h], g])
                    for p in P:
                        for p2 in P:
                            if p < p2:
                                cl([-X[t, i, j, p], -X[t, i, h, p2], g])

    def top_of(t, i):
        if case == '3k':
            return i if t < k - 1 else (i + 1) % n
        return i if t < k - 1 else 1 - i
    for t in T:
        for i in I:
            if case == 'c2' and i == 2:
                continue
            cl([X[t, i, top_of(t, i), 0]])
    if case == 'c2':
        cl([-X[t, 2, 2, 0] for t in T])
    if '--units' in a:   # cube units (cube-and-conquer)
        for u in a[a.index('--units') + 1].split(','):
            cl([int(u)])
    Q = {}

    def qvar(q, part):
        key = (q, part)
        if key not in Q:
            v = var()
            Q[key] = v
            for t in T:
                nx = q[(t + 1) % k]
                cl([-v, A[t, q[t], nx] if part[t] is None else G[t, q[t], nx, part[t]]])
        return Q[key]
    fams = list(itertools.product(I, repeat=k))

    def cut(mu):
        pr = [dict() for _ in T]
        for f in mu:
            for t in T:
                pr[t][f[t]] = f[(t + 1) % k]
        c = [-A[t, f[t], f[(t + 1) % k]] for f in mu for t in T]
        if PATH:
            # --path: "some family blocks mu" as reachability along improving arcs (size O(k) per cut, no 3^k terms).
            # arc (t,i)->(t+1,j) is improving for mu iff (t,i) lists j and (unmatched, or j strictly above partner).
            def arc(t, i, j):
                p = pr[t].get(i)
                if p is None:
                    return A[t, i, j]
                if p == j:
                    return None
                return G[t, i, j, p]
            for i0 in I:
                prev = {i0: None}          # None = constant true (start agent (0,i0))
                for t in T:
                    cur = {}
                    for j in I:
                        if t == k - 1 and j != i0:
                            continue       # the walk must close at (0,i0)
                        terms = []
                        for i, rv in prev.items():
                            e = arc(t, i, j)
                            if e is None:
                                continue
                            if rv is None:
                                terms.append(e)
                            else:
                                pv = var()
                                cl([-pv, rv])
                                cl([-pv, e])
                                terms.append(pv)
                        if terms:
                            r = var()
                            cl([-r] + terms)
                            cur[j] = r
                    prev = cur
                if i0 in prev:
                    c.append(prev[i0])
            cl(c)
            return
        for q in fams:
            part = tuple(pr[t].get(q[t]) for t in T)
            if any(part[t] == q[(t + 1) % k] for t in T):
                continue
            c.append(qvar(q, part))
        cl(c)
    t0 = time.time()
    it = 0
    ncuts = 0
    while it < maxit:
        it += 1
        if not sv.solve():
            if dump and sfh:
                sfh.close()
                hsh = hashlib.sha256()
                with (gzip.open(dump, 'wt', compresslevel=6) if dump.endswith('.gz') else open(dump, 'w')) as fo, \
                        (gzip.open(stream, 'rt') if stream.endswith('.gz') else open(stream)) as fi:
                    h = 'p cnf %d %d\n' % (nv[0], ncl[0])
                    fo.write(h); hsh.update(h.encode())
                    for ln in fi:
                        fo.write(ln); hsh.update(ln.encode())
                os.remove(stream)
                print('ENC2_DUMP %s sha256(uncompressed)=%s' % (dump, hsh.hexdigest()), flush=True)
            print('ENC2_OUTER_UNSAT k=%d case=%s it=%d cuts=%d vars=%d clauses=%d s=%.1f' % (
                k, case, it, ncuts, nv[0], ncl[0], time.time() - t0), flush=True)
            return
        m = set(l for l in sv.get_model() if l > 0)
        lists = {}
        for t in T:
            for i in I:
                ent = []
                for j in I:
                    if A[t, i, j] in m:
                        p = [p for p in P if X[t, i, j, p] in m]
                        assert len(p) == 1
                        ent.append((p[0], j))
                ent.sort()
                assert [e[0] for e in ent] == list(range(len(ent)))
                lists[t, i] = [j for _, j in ent]
        rank = {(t, i, j): r for (t, i), L in lists.items() for r, j in enumerate(L)}
        # acceptable families by DFS along lists
        acc = []

        def dfs(pref):
            t = len(pref) - 1
            for j in lists[t, pref[-1]]:
                if t == k - 1:
                    if j == pref[0]:
                        acc.append(tuple(pref))
                else:
                    dfs(pref + [j])
        for i0 in I:
            dfs([i0])
        stable = []
        used = [[False] * n for _ in T]
        chosen = []

        def is_stable():
            part = [[None] * n for _ in T]
            for f in chosen:
                for t in T:
                    part[t][f[t]] = f[(t + 1) % k]
            for q in acc:
                blocks = True
                for t in T:
                    p = part[t][q[t]]
                    if p is not None and rank[t, q[t], q[(t + 1) % k]] >= rank[t, q[t], p]:
                        blocks = False
                        break
                if blocks:
                    return False
            return True

        def rec(s):
            if len(stable) >= 64:
                return
            if is_stable():
                stable.append(list(chosen))
            for x in range(s, len(acc)):
                f = acc[x]
                if any(used[t][f[t]] for t in T):
                    continue
                for t in T:
                    used[t][f[t]] = True
                chosen.append(f)
                rec(x + 1)
                chosen.pop()
                for t in T:
                    used[t][f[t]] = False
        rec(0)
        if not stable:
            print('ENC2_FOUND k=%d case=%s it=%d s=%.1f' % (k, case, it, time.time() - t0), flush=True)
            txt = '# found by enc2.py k=%d case=%s it=%d\n%d %d\n' % (k, case, it, k, n)
            txt += ''.join('%d %d : %s\n' % (t, i, ' '.join(map(str, lists[t, i]))) for t in T for i in I)
            print(txt, flush=True)
            if outf:
                open(outf, 'w').write(txt)
            return
        for mu in (rng.sample(stable, M) if len(stable) > M else stable):
            cut(mu)
            ncuts += 1
        if it % 100 == 0:
            print('it=%d cuts=%d vars=%d clauses=%d s=%.1f' % (it, ncuts, nv[0], ncl[0], time.time() - t0), flush=True)
        if MEMCAP and it % 25 == 0:
            import resource
            mr = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            if mr > MEMCAP * 1024 * 1024:
                print('ENC2_MEMCAP it=%d cuts=%d vars=%d clauses=%d s=%.1f maxrss_bytes=%d' % (
                    it, ncuts, nv[0], ncl[0], time.time() - t0, mr), flush=True)
                return
    print('ENC2_MAXIT', it)


if __name__ == '__main__':
    main()
