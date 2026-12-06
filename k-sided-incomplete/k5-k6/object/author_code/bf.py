#!/usr/bin/env python3
"""Brute-force validator (lens k-n3, written separately from tm.py; stdlib only).
Enumerates ALL k-DSMI-CYC instances with n agents per type (every agent: any strict list over any subset of the next
type), and for each one all matchings (sets of agent-disjoint acceptable families) and all candidate blocking families,
directly from the Lam-Plaxton definition. Prints how many instances have no weakly stable matching.
usage: bf.py N K"""
import itertools, sys
if sys.argv[1] == "--ksm":   # check one instance file (kkernel/enum_kdsmi .ksm format)
    rows = [l.split('#')[0].strip() for l in open(sys.argv[2])]
    rows = [r for r in rows if r]
    K, N = map(int, rows[0].split())
    blk = [[None] * N for _ in range(K)]
    for r in rows[1:]:
        a, b = r.split(':')
        t, i = map(int, a.split())
        blk[t][i] = tuple(map(int, b.split()))
    SINGLE = [tuple(tuple(x) for x in blk)]
else:
    N, K = int(sys.argv[1]), int(sys.argv[2])
    SINGLE = None
lists = [l for r in range(N + 1) for l in itertools.permutations(range(N), r)]
fams_all = list(itertools.product(range(N), repeat=K))
nbad = 0; ninst = 0; example = None
agent_lists = list(itertools.product(lists, repeat=N))   # one type's block
for inst in (SINGLE if SINGLE else itertools.product(agent_lists, repeat=K)):
    ninst += 1
    rank = [[{y: j for j, y in enumerate(inst[t][x])} for x in range(N)] for t in range(K)]
    fams = [f for f in fams_all if all(f[(t + 1) % K] in rank[t][f[t]] for t in range(K))]
    # matchings: all sets of pairwise agent-disjoint families
    found = False
    def blocked(part):
        for q in fams:
            ok = True
            for t in range(K):
                x, y = q[t], q[(t + 1) % K]
                p = part[t].get(x)
                if p is not None and not (rank[t][x][y] < rank[t][x][p]):
                    ok = False; break
            if ok:
                return True
        return False
    def rec(i, used, chosen):
        global found
        if found:
            return
        part = [dict() for _ in range(K)]
        for f in chosen:
            for t in range(K):
                part[t][f[t]] = f[(t + 1) % K]
        if not blocked(part):
            found = True; return
        for j in range(i, len(fams)):
            f = fams[j]
            if all(f[t] not in used[t] for t in range(K)):
                for t in range(K): used[t].add(f[t])
                rec(j + 1, used, chosen + [f])
                for t in range(K): used[t].discard(f[t])
    rec(0, [set() for _ in range(K)], [])
    if not found:
        nbad += 1
        if example is None:
            example = inst
print(f"N={N} K={K} instances={ninst} no_weakly_stable={nbad}")
if example is not None:
    print("example", example)
