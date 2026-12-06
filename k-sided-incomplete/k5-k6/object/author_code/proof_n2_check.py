#!/usr/bin/env python3
"""Mechanical test of the written n = 2 proof (proof_n2.md, lens k-n3).  For EVERY k-DSMI-CYC instance with n = 2
(all 25^k instances), build the matching that the proof prescribes (Steps 1-3, F3/F5/F6) and verify by a direct
blocking scan (Lam-Plaxton definition) that it is weakly stable.  Stdlib only; shares no code with tm.py or bf.py.
usage: proof_n2_check.py K"""
import itertools, sys
K = int(sys.argv[1]); N = 2
lists = [l for r in range(3) for l in itertools.permutations(range(2), r)]

def blocks(inst, M):
    part = {}
    for f in M:
        for t in range(K):
            part[(t, f[t])] = f[(t + 1) % K]
    for q in itertools.product(range(2), repeat=K):
        ok = True
        for t in range(K):
            l = inst[t][q[t]]; y = q[(t + 1) % K]
            if y not in l:
                ok = False; break
            p = part.get((t, q[t]))
            if p is not None and not (l.index(y) < l.index(p)):
                ok = False; break
        if ok:
            return q
    return None

def acceptable(inst, f):
    return all(f[(t + 1) % K] in inst[t][f[t]] for t in range(K))

def prescribed(inst):
    fams = [f for f in itertools.product(range(2), repeat=K) if acceptable(inst, f)]
    # Step 1: an agent with empty list -> best family for the other agent of its type
    for t in range(K):
        for j in range(2):
            if len(inst[t][j]) == 0:
                v = 1 - j
                cand = [f for f in fams if f[t] == v]
                if not cand:
                    return [], 'S1-empty'
                l = inst[t][v]
                return [min(cand, key=lambda f: l.index(f[(t + 1) % K]))], 'S1'
    # Step 2: top-choice function; look for a top family (k-cycle of tau)
    tau = {(t, j): ((t + 1) % K, inst[t][j][0]) for t in range(K) for j in range(2)}
    for j0 in range(2):
        a = (0, j0); path = [a]
        for _ in range(K):
            a = tau[a]; path.append(a)
        if path[K] == path[0]:
            T = tuple(path[t][1] for t in range(K))
            Tb = tuple(1 - x for x in T)
            return ([T, Tb] if acceptable(inst, Tb) else [T]), 'S2-top'
    # Step 3: tau is one 2k-cycle a_0 .. a_{2k-1} starting at (0,0)
    A = [(0, 0)]
    for _ in range(2 * K - 1):
        A.append(tau[A[-1]])
    assert tau[A[-1]] == A[0] and len(set(A)) == 2 * K
    I = {i for i in range(2 * K) if len(inst[A[i][0]][A[i][1]]) == 2}
    def g(i):
        mem = [A[i]] + [A[(i + k + K) % (2 * K)] for k in range(1, K)]
        f = [None] * K
        for (t, j) in mem:
            f[t] = j
        return tuple(f)
    if not I:
        return [], 'F4-empty'
    for i in sorted(I):
        if (i + K) % (2 * K) in I:
            return [g(i), g((i + K) % (2 * K))], 'F3-perfect'
    for i in sorted(I):
        if (i + K - 1) % (2 * K) not in I:
            return [g(i)], 'F5-single'
    assert K % 2 == 1 and len(I) == K and len({i % 2 for i in I}) == 1, 'F5 closure claim fails'
    E = [None] * K
    for i in I:
        E[A[i][0]] = A[i][1]
    return [tuple(E)], 'F6-flexible'

from collections import Counter
cnt = Counter(); fails = 0
for inst in itertools.product(itertools.product(lists, repeat=2), repeat=K):
    M, why = prescribed(inst)
    for f in M:
        assert acceptable(inst, f)
    if len(M) == 2:
        assert all(M[0][t] != M[1][t] for t in range(K))
    q = blocks(inst, M)
    cnt[why] += 1
    if q is not None:
        fails += 1
        if fails < 5:
            print("FAIL", inst, M, why, "blocked by", q)
print(f"K={K} instances={sum(cnt.values())} prescribed_matching_blocked={fails} cases={dict(sorted(cnt.items()))}")
