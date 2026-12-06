#!/usr/bin/env python3
"""[lens k-n3 copy of kdsm-sibling kkernel.py; ONLY change: option --tops CYCLE fixes every agent's top choice:
CYCLE = "15" means tau(t,j) = (t+1, j) for t < k-1 and tau(k-1, j) = (0, j+1 mod n) (a single kn-cycle, WLOG by
relabelling types 1..k-1 along tau and conjugating the composite n-cycle to j -> j+1). Do not combine with --sb.]
k-DSMI-CYC kernel search (incomplete lists, weak stability), complete formulation over ALL matchings.

Model (Lam and Plaxton 2022, Section 2.1, quoted in NOTES.md): k types, n agents per type; agent (t, i) has a strict
list over a subset of type t+1 (mod k). A matching is a set of agent-disjoint families (a_0, ..., a_{k-1}) in which
a_{t+1} is on a_t's list for every t. A family blocks mu if every member a_t prefers a_{t+1} to its partner mu(a_t)
(an unmatched agent prefers every listed agent). Weakly stable = no blocking family.

Variables: L[a][x] (a lists x); R[a][x][y] (x above y in a linear order of ALL next-type agents; listed agents form
the top segment: L[x] & ~L[y] -> R[x][y]).  s(a,x,y) := L[a][x] & R[a][x][y]  (strict preference over partner y),
s(a,x,none) := L[a][x].  For every matching mu (every set of agent-disjoint families, acceptability NOT assumed):
   clause  OR_{f in mu, t} ~L[f_t][f_{t+1}]   OR   OR_{q family} B(q, mu)
with B(q, mu) -> s(q_t, q_{t+1}, mu(q_t)) for all t (q skipped if q_{t+1} = mu(q_t) for some t).
The formula is SAT iff some n-per-type instance with no weakly stable matching exists.  Optional:
  --maxlen Lmax   every list has at most Lmax entries;  --minimize  report the number of entries.
Usage: kkernel.py K N [--proof FILE.drat] [--cnf FILE.cnf] [--maxlen L] [--out FILE.ksm]
"""
import itertools, sys, time, json, hashlib
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType


def matchings(k, n):
    """All sets of agent-disjoint families (families = k-tuples (i_0..i_{k-1}) of indices), as lists of tuples."""
    out = []
    for r in range(0, n + 1):
        for subsets in itertools.product(itertools.combinations(range(n), r), repeat=k):
            base = subsets[0]
            for perms in itertools.product(itertools.permutations(range(r)), repeat=k - 1):
                fams = []
                for j in range(r):
                    fams.append((base[j],) + tuple(subsets[t + 1][perms[t][j]] for t in range(k - 1)))
                out.append(tuple(fams))
    return out


def main():
    a = sys.argv[1:]
    k, n = int(a[0]), int(a[1])
    proof = a[a.index("--proof") + 1] if "--proof" in a else None
    cnfout = a[a.index("--cnf") + 1] if "--cnf" in a else None
    maxlen = int(a[a.index("--maxlen") + 1]) if "--maxlen" in a else None
    outf = a[a.index("--out") + 1] if "--out" in a else None
    t0 = time.time()
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]
    agents = [(t, i) for t in range(k) for i in range(n)]
    L = {(t, i, x): new() for (t, i) in agents for x in range(n)}
    R = {}
    for (t, i) in agents:
        for x in range(n):
            for y in range(n):
                if x < y:
                    R[(t, i, x, y)] = new()
    def r(t, i, x, y):
        return R[(t, i, x, y)] if x < y else -R[(t, i, y, x)]
    cls = []
    for (t, i) in agents:
        for x, y, z in itertools.permutations(range(n), 3):
            cls.append([-r(t, i, x, y), -r(t, i, y, z), r(t, i, x, z)])
        for x in range(n):
            for y in range(n):
                if x != y:
                    cls.append([-L[(t, i, x)], L[(t, i, y)], r(t, i, x, y)])  # listed above unlisted
    S = {}
    def s(t, i, x, y):  # y None = unmatched
        if y is None:
            return L[(t, i, x)]
        key = (t, i, x, y)
        if key not in S:
            v = new(); S[key] = v
            cls.append([-v, L[(t, i, x)]]); cls.append([-v, r(t, i, x, y)])
        return S[key]
    B = {}
    fams = list(itertools.product(range(n), repeat=k))
    ms = matchings(k, n)
    for mu in ms:
        part = [dict() for _ in range(k)]  # part[t][i] = index of next-type partner
        for f in mu:
            for t in range(k):
                part[t][f[t]] = f[(t + 1) % k]
        cl = []
        for f in mu:
            for t in range(k):
                cl.append(-L[(t, f[t], f[(t + 1) % k])])
        for q in fams:
            ok = True
            key = [q]
            for t in range(k):
                p = part[t].get(q[t])
                if p == q[(t + 1) % k]:
                    ok = False; break
                key.append(p)
            if not ok:
                continue
            key = tuple(key)
            if key not in B:
                v = new(); B[key] = v
                for t in range(k):
                    cls.append([-v, s(t, q[t], q[(t + 1) % k], part[t].get(q[t]))])
            cl.append(B[key])
        cls.append(cl)
    if "--tops" in a:
        assert "--sb" not in a
        for (t, i) in agents:
            top = i if t < k - 1 else (i + 1) % n
            cls.append([L[(t, i, top)]])
            for y in range(n):
                if y != top:
                    cls.append([r(t, i, top, y)])
    if "--c2" in a:
        # Case C2 (n = 3): tau on active agents has one 2k-cycle; its agents relabelled 0, 1 at every type, straight for
        # t < k-1, swapped at the last step; third agents (label 2) unconstrained (any list, possibly empty), except
        # that they do not form a top family (a top family gives a weakly stable matching: top-family argument, PROOFS.md S2)
        assert n == 3 and "--sb" not in a and "--tops" not in a
        for t in range(k):
            for i in range(2):
                top = i if t < k - 1 else 1 - i
                cls.append([L[(t, i, top)]])
                for y in range(n):
                    if y != top:
                        cls.append([r(t, i, top, y)])
        cls.append([lit for t in range(k) for lit in (-L[(t, 2, 2)], -r(t, 2, 2, 0), -r(t, 2, 2, 1))])
    if "--empty02" in a:
        # Case E: agent (0, 2) has an empty list (WLOG with --sb: rotate types so that a type holding an empty-list
        # agent is type 0; sorting by out-length puts an out-length-0 agent last)
        assert "--sb" in a
        for x in range(n):
            cls.append([-L[(0, 2, x)]])
    if "--sb" in a:
        # (1) relevance: every listed entry lies on some acceptable family (WLOG: an entry on no family can be
        #     deleted without changing families or any strict comparison between agents on families).
        F = {}
        for q in fams:
            v = new(); F[q] = v
            for t in range(k):
                cls.append([-v, L[(t, q[t], q[(t + 1) % k])]])
        for (t, i) in agents:
            for x in range(n):
                cls.append([-L[(t, i, x)]] + [F[q] for q in fams if q[t] == i and q[(t + 1) % k] == x])
        # (2) within each type, agents sorted by (out-length, in-degree) non-increasing, lexicographically
        #     (both are relabelling invariants; each type is relabelled independently, so all sorts hold at once).
        from itertools import combinations
        def unary(lits):
            m = len(lits); g = {}
            for j in range(1, m + 1):
                v = new(); g[j] = v
                for T in combinations(lits, m - j + 1):
                    cls.append([-v] + list(T))
                for U in combinations(lits, j):
                    cls.append([v] + [-u for u in U])
            return g
        gout = {(t, i): unary([L[(t, i, x)] for x in range(n)]) for (t, i) in agents}
        gin = {(t, i): unary([L[((t - 1) % k, y, i)] for y in range(n)]) for (t, i) in agents}
        for t in range(k):
            for i in range(n - 1):
                A, Bq = (t, i), (t, i + 1)
                for j in range(1, n + 1):
                    cls.append([-gout[Bq][j], gout[A][j]])
                ds = []
                for j in range(1, n + 1):
                    d = new(); ds.append(d)
                    cls.append([-d, gout[A][j]]); cls.append([-d, -gout[Bq][j]])
                for j in range(1, n + 1):
                    cls.append([-gin[Bq][j], gin[A][j]] + ds)
    if "--typemax" in a:
        T0, M0 = int(a[a.index("--typemax") + 1]), int(a[a.index("--typemax") + 2])
        enc = CardEnc.atmost([L[(T0, i, x)] for i in range(n) for x in range(n)], bound=M0, top_id=nv[0], encoding=EncType.seqcounter)
        nv[0] = max(nv[0], enc.nv); cls.extend(enc.clauses)
    if maxlen is not None:
        for (t, i) in agents:
            enc = CardEnc.atmost([L[(t, i, x)] for x in range(n)], bound=maxlen, top_id=nv[0], encoding=EncType.seqcounter)
            nv[0] = max(nv[0], enc.nv)
            cls.extend(enc.clauses)
    gen = time.time() - t0
    print(f"k={k} n={n} matchings={len(ms)} vars={nv[0]} clauses={len(cls)} gen_s={gen:.1f}", flush=True)
    if cnfout:
        with open(cnfout, "w") as fh:
            fh.write(f"p cnf {nv[0]} {len(cls)}\n")
            for c in cls:
                fh.write(" ".join(map(str, c)) + " 0\n")
        print("cnf_sha256", hashlib.sha256(open(cnfout, 'rb').read()).hexdigest())
    if "--tops2all" in a or "--tops2D" in a:
        assert n == 3 and "--sb" not in a and "--tops" not in a
        DEAD = "--tops2D" in a   # value 3 in a pattern = agent (t, 2) has an empty list (dead)
        sv = Solver(name="cadical195", bootstrap_with=cls)
        nsat = nuns = 0
        for pat in itertools.product(range(4 if DEAD else 3), repeat=k):
            if all(c == 2 for c in pat):
                continue  # third agents form a k-cycle = top family (excluded by top-family argument, PROOFS.md S2)
            if DEAD and 3 not in pat:
                continue  # covered by --tops2all
            ass = []
            for (t, i) in agents:
                if i < 2:
                    top = i if t < k - 1 else 1 - i
                else:
                    top = pat[t]
                if top == 3:
                    ass.extend(-L[(t, i, x)] for x in range(n))
                    continue
                ass.append(L[(t, i, top)])
                for y in range(n):
                    if y != top:
                        ass.append(r(t, i, top, y))
            t1 = time.time()
            res = sv.solve(assumptions=ass)
            if res:
                nsat += 1
                mod = set(l for l in sv.get_model() if l > 0)
                print("CASE", pat, "SAT", flush=True)
                lists = {}
                for (t, i) in agents:
                    lst = [x for x in range(n) if L[(t, i, x)] in mod]
                    import functools
                    def better(x, y, t=t, i=i):
                        return r(t, i, x, y) in mod if r(t, i, x, y) > 0 else -r(t, i, x, y) not in mod
                    lst.sort(key=functools.cmp_to_key(lambda x, y: -1 if better(x, y) else 1))
                    lists[f"{t},{i}"] = lst
                print("MODEL", json.dumps(lists), flush=True)
            else:
                nuns += 1
                print("CASE", pat, "UNSAT", f"{time.time()-t1:.2f}s", flush=True)
        print(f"{'TOPS2D' if DEAD else 'TOPS2ALL'} cases={nsat+nuns} sat={nsat} unsat={nuns} total_s={time.time()-t0:.1f}", flush=True)
        return
    sv = Solver(name="cadical195", bootstrap_with=cls, with_proof=bool(proof))
    t1 = time.time()
    res = sv.solve()
    print(f"result={'SAT' if res else 'UNSAT'} solve_s={time.time()-t1:.1f}", flush=True)
    if res:
        mod = set(l for l in sv.get_model() if l > 0)
        lists = {}
        tot = 0
        for (t, i) in agents:
            lst = [x for x in range(n) if L[(t, i, x)] in mod]
            def better(x, y):
                return r(t, i, x, y) in mod if r(t, i, x, y) > 0 else -r(t, i, x, y) not in mod
            import functools
            lst.sort(key=functools.cmp_to_key(lambda x, y: -1 if better(x, y) else 1))
            lists[f"{t},{i}"] = lst
            tot += len(lst)
        print("entries", tot)
        print(json.dumps(lists))
        if outf:
            with open(outf, "w") as fh:
                fh.write(f"# k-DSMI-CYC instance from kkernel.py k={k} n={n}; line per agent: type index : list (best first)\n")
                fh.write(f"{k} {n}\n")
                for (t, i) in agents:
                    fh.write(f"{t} {i} : " + " ".join(map(str, lists[f'{t},{i}'])) + "\n")
    elif proof:
        with open(proof, "w") as fh:
            for ln in sv.get_proof():
                fh.write(ln + "\n")
        print("proof written", proof)


if __name__ == "__main__":
    main()
