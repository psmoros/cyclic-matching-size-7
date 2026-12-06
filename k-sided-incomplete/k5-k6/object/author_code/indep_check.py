#!/usr/bin/env python3
"""Lens k-n3-2: separately written weak-stability checker for k-DSMI-CYC (shares no code with kcegar*.py).
Input: a .ksm file as written by kcegar.py --out: comment lines '#', then 'k n', then lines 't i : x y z' (agent i of
type t lists agents x, y, z of type t+1 mod k, best first; an empty list is allowed).
Enumerates EVERY matching (every set of agent-disjoint acceptable families, the empty set included) and counts the
weakly stable ones. A family q = (q_0..q_{k-1}) is acceptable iff q_{t+1} is on (t, q_t)'s list for all t; q blocks M
iff q is acceptable and every (t, q_t) is unmatched in M or ranks q_{t+1} strictly above its M-partner.
usage: indep_check.py FILE.ksm"""
import sys, itertools
rows = [ln.split('#')[0].strip() for ln in open(sys.argv[1])]
rows = [r for r in rows if r]
k, n = map(int, rows[0].split())
pref = {}
for r in rows[1:]:
    head, _, tail = r.partition(':')
    t, i = map(int, head.split())
    pref[(t, i)] = [int(x) for x in tail.split()]
assert len(pref) == k * n
rank = {(t, i): {x: p for p, x in enumerate(pref[(t, i)])} for (t, i) in pref}
acc = [q for q in itertools.product(range(n), repeat=k)
       if all(q[(t + 1) % k] in rank[(t, q[t])] for t in range(k))]
nmatch = 0; nstable = 0; witness = None
def blocks(q, partner):
    for t in range(k):
        p = partner.get((t, q[t]))
        if p is not None and rank[(t, q[t])][q[(t + 1) % k]] >= rank[(t, q[t])][p]:
            return False
    return True
def rec(start, chosen, partner):
    global nmatch, nstable, witness
    nmatch += 1
    if not any(blocks(q, partner) for q in acc):
        nstable += 1
        if witness is None:
            witness = list(chosen)
    for j in range(start, len(acc)):
        q = acc[j]
        if any((t, q[t]) in partner for t in range(k)):
            continue
        for t in range(k):
            partner[(t, q[t])] = q[(t + 1) % k]
        chosen.append(q)
        rec(j + 1, chosen, partner)
        chosen.pop()
        for t in range(k):
            del partner[(t, q[t])]
rec(0, [], {})
print(f"k={k} n={n} acceptable_families={len(acc)} matchings={nmatch} weakly_stable={nstable} witness={witness}")
