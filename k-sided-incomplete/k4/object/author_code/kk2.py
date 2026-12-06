#!/usr/bin/env python3
"""kk2.py : SECOND, separately written encoding of "is there a k-DSMI-CYC instance with n agents per type and no
weakly stable matching?" (written from the definition only; shares no code with kkernel.py / kcegar.py).

Position encoding: Pos[a][x][p] (agent a puts next-type agent x at list position p, 0 = best), Un[a][x] (x unlisted).
Exactly one of {Pos[a][x][0..n-1], Un[a][x]} per (a, x); at most one x per (a, p); positions used contiguously
(position p+1 used -> position p used).
Prefer(a, x, y) [a lists x above listed y] is an auxiliary W with W -> ~Un[a][x], W -> ~Un[a][y] and, for every p,
W & Pos[a][x][p] -> OR_{p' > p} Pos[a][y][p'].
Matchings: every set of agent-disjoint families (recursion over the family list, any acceptability).
Cut for matching M: OR_{f in M, t} Un[f_t][f_{t+1}]  OR  OR_{q} Z(q, M), with Z -> [~Un[q_t][q_{t+1}] if q_t is
unmatched in M, else Prefer(q_t, q_{t+1}, M(q_t))] for all t (q skipped if some q_{t+1} = M(q_t)).
Symmetry/relevance clauses (sound by the argument in NOTES.md, re-implemented differently here):
  relevance: ~Un[a][x] -> OR of Acc(q) over families q through arc a->x, Acc(q) -> ~Un on all arcs of q;
  order: inside each type, (out-length, in-degree) lexicographically non-increasing in the agent index, written with
  exact-value indicators EX[a][v] <-> (count = v) and forbidden value pairs.
The proof is written to a file (pysat's proof TemporaryFile is replaced by a named file, as in chord6 regen6s.py),
so it never sits in memory.
Usage: kk2.py K N OUTPREFIX [--solver cadical153|glucose4]   -> OUTPREFIX.cnf, OUTPREFIX.drat (if UNSAT), verdict line
"""
import sys, os, itertools, time, hashlib
import pysat.solvers as PS
from pysat.solvers import Solver


def main():
    K, N, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    solver = sys.argv[sys.argv.index("--solver") + 1] if "--solver" in sys.argv else "cadical153"
    top = [0]
    C = []
    def nv():
        top[0] += 1
        return top[0]
    ag = [(t, i) for t in range(K) for i in range(N)]
    Pos = {(a, x, p): nv() for a in ag for x in range(N) for p in range(N)}
    Un = {(a, x): nv() for a in ag for x in range(N)}
    for a in ag:
        for x in range(N):
            opts = [Pos[(a, x, p)] for p in range(N)] + [Un[(a, x)]]
            C.append(opts)
            for u, v in itertools.combinations(opts, 2):
                C.append([-u, -v])
        for p in range(N):
            for x, y in itertools.combinations(range(N), 2):
                C.append([-Pos[(a, x, p)], -Pos[(a, y, p)]])
        for p in range(N - 1):
            C.append([-Pos[(a, x, p + 1)] for x in range(N)][:0] + [Pos[(a, x, p)] for x in range(N)] + [-Pos[(a, x0, p + 1)] for x0 in range(N)][:1])
            # the line above only covers x0 = 0; add the rest explicitly
            for x0 in range(1, N):
                C.append([Pos[(a, x, p)] for x in range(N)] + [-Pos[(a, x0, p + 1)]])
    W = {}
    def prefer(a, x, y):
        key = (a, x, y)
        if key not in W:
            w = nv(); W[key] = w
            C.append([-w, -Un[(a, x)]]); C.append([-w, -Un[(a, y)]])
            for p in range(N):
                C.append([-w, -Pos[(a, x, p)]] + [Pos[(a, y, pp)] for pp in range(p + 1, N)])
        return W[key]
    def nxt(t):
        return (t + 1) % K
    fam = list(itertools.product(range(N), repeat=K))
    # relevance
    Acc = {}
    for q in fam:
        v = nv(); Acc[q] = v
        for t in range(K):
            C.append([-v, -Un[((t, q[t]), q[nxt(t)])]])
    for (t, i) in ag:
        for x in range(N):
            C.append([Un[((t, i), x)]] + [Acc[q] for q in fam if q[t] == i and q[nxt(t)] == x])
    # exact-count indicators
    def exact(lits):
        m = len(lits); ex = []
        for v in range(m + 1):
            e = nv(); ex.append(e)
        # each assignment pattern of the m literals fixes the count: clause for every pattern
        for bits in itertools.product([0, 1], repeat=m):
            cnt = sum(bits)
            C.append([(-l if b else l) for l, b in zip(lits, bits)] + [ex[cnt]])
        for u, v in itertools.combinations(ex, 2):
            C.append([-u, -v])
        return ex
    EO = {(t, i): exact([-Un[((t, i), x)] for x in range(N)]) for (t, i) in ag}
    EI = {(t, i): exact([-Un[(((t - 1) % K, j), i)] for j in range(N)]) for (t, i) in ag}
    for t in range(K):
        for i in range(N - 1):
            A, B = (t, i), (t, i + 1)
            for v in range(N + 1):
                for v2 in range(v + 1, N + 1):
                    C.append([-EO[A][v], -EO[B][v2]])
                for w in range(N + 1):
                    for w2 in range(w + 1, N + 1):
                        C.append([-EO[A][v], -EO[B][v], -EI[A][w], -EI[B][w2]])
    # matchings
    Z = {}
    nm = [0]
    used = [set() for _ in range(K)]
    chosen = []
    def cut():
        nm[0] += 1
        part = {}
        for f in chosen:
            for t in range(K):
                part[(t, f[t])] = f[nxt(t)]
        cl = [Un[((t, f[t]), f[nxt(t)])] for f in chosen for t in range(K)]
        for q in fam:
            if any(part.get((t, q[t])) == q[nxt(t)] for t in range(K)):
                continue
            key = (q,) + tuple(part.get((t, q[t])) for t in range(K))
            if key not in Z:
                z = nv(); Z[key] = z
                for t in range(K):
                    p = part.get((t, q[t]))
                    C.append([-z, -Un[((t, q[t]), q[nxt(t)])]] if p is None else [-z, prefer((t, q[t]), q[nxt(t)], p)])
            cl.append(Z[key])
        C.append(cl)
    def rec(j0):
        cut()
        for j in range(j0, len(fam)):
            f = fam[j]
            if any(f[t] in used[t] for t in range(K)):
                continue
            for t in range(K):
                used[t].add(f[t])
            chosen.append(f)
            rec(j + 1)
            chosen.pop()
            for t in range(K):
                used[t].discard(f[t])
    rec(0)
    with open(outp + ".cnf", "w") as fh:
        fh.write(f"p cnf {top[0]} {len(C)}\n")
        for c in C:
            fh.write(" ".join(map(str, c)) + " 0\n")
    sha = hashlib.sha256(open(outp + ".cnf", "rb").read()).hexdigest()
    print(f"kk2 K={K} N={N} matchings={nm[0]} vars={top[0]} clauses={len(C)} cnf_sha256={sha}", flush=True)
    if "--noproof" in sys.argv:
        pf = open(os.devnull, "w")
        s = Solver(name=solver, bootstrap_with=C)
    else:
        pf = open(outp + ".drat", "w+b")
        orig = PS.tempfile.TemporaryFile
        PS.tempfile.TemporaryFile = lambda *x, **k: pf
        s = Solver(name=solver, bootstrap_with=C, with_proof=True)
        PS.tempfile.TemporaryFile = orig
    t0 = time.time()
    res = s.solve()
    print(f"kk2 result={'SAT' if res else 'UNSAT'} solver={solver} solve_s={time.time()-t0:.1f}", flush=True)
    if res:
        m = set(l for l in s.get_model() if l > 0)
        for a in ag:
            lst = sorted([x for x in range(N) if Un[(a, x)] not in m], key=lambda x: [p for p in range(N) if Pos[(a, x, p)] in m][0])
            print(a[0], a[1], ":", *lst)
    s.delete()
    try:
        pf.flush(); pf.close()
    except ValueError:
        pass


if __name__ == "__main__":
    main()
