#!/usr/bin/env python3
"""Subdivision lift (Lam and Plaxton, Theory of Computing Systems 2022, section 3.1 and Lemma 1: chains of
single-entry dummy agents; Lerner and Lerner 2022, concluding remarks, for the economy E <= n; restated in the claim's
PROOFS.md LIFT): given a k-DSMI-CYC instance
(.ksm) and a type T whose agents have E relevant entries in total (E <= n), insert m new types between T and T+1;
every entry (a -> x) of a type-T agent a becomes a chain a -> c_1 -> ... -> c_m -> x of new agents (one new agent per
entry in each new type, padded with empty-list agents up to n).  a keeps the order of its list (x replaced by c_1 of
the edge); each c_j lists only the next chain agent.  Output: a (k+m)-DSMI-CYC instance with n per type whose families
correspond one to one to the old families, with the same blocking relation.
Usage: subdivide.py IN.ksm T m OUT.ksm"""
import sys
inp, T, m, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
rows = [ln.split('#')[0].strip() for ln in open(inp)]
rows = [r for r in rows if r]
k, n = map(int, rows[0].split())
lists = {}
for r in rows[1:]:
    left, right = r.split(':')
    t, i = map(int, left.split())
    lists[(t, i)] = list(map(int, right.split()))
edges = [(i, x) for i in range(n) for x in lists[(T, i)]]
assert len(edges) <= n, "type T has more entries than n"
eid = {e: j for j, e in enumerate(edges)}
K2 = k + m
def newtype(t):  # old type t -> new type index
    return t if t <= T else t + m
out = {}
for (t, i), L in lists.items():
    if t == T:
        out[(newtype(t), i)] = [eid[(i, x)] for x in L]
    else:
        out[(newtype(t), i)] = list(L)
for j in range(1, m + 1):
    tt = T + j
    for e, (i, x) in enumerate(edges):
        out[(tt, e)] = [x] if j == m else [e]
    for e in range(len(edges), n):
        out[(tt, e)] = []
with open(outp, 'w') as fh:
    fh.write(f"# subdivision of {inp}: type {T} edges subdivided by {m} new types; edges={edges}\n{K2} {n}\n")
    for t in range(K2):
        for i in range(n):
            fh.write(f"{t} {i} : " + " ".join(map(str, out[(t, i)])) + "\n")
print("wrote", outp, "k=", K2, "n=", n, "edges", len(edges))
