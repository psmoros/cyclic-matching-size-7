#!/usr/bin/env python3
"""Stdlib certificate table for a k-DSMI-CYC instance (.ksm): lists the acceptable families and, for every matching
(every set of agent-disjoint acceptable families, including the empty one), one blocking family.  Exit 0 iff every
matching is blocked.  Agent names: type letters A, B, C, D, ... with index.  Usage: cert_table.py FILE.ksm"""
import sys, itertools
rows = [ln.split('#')[0].strip() for ln in open(sys.argv[1])]
rows = [r for r in rows if r]
k, n = map(int, rows[0].split())
rank = {}
for r in rows[1:]:
    left, right = r.split(':')
    t, i = map(int, left.split())
    for pos, x in enumerate(map(int, right.split())):
        rank[(t, i, x)] = pos
fams = [q for q in itertools.product(range(n), repeat=k) if all((t, q[t], q[(t + 1) % k]) in rank for t in range(k))]
name = lambda q: "(" + " ".join("ABCDEFGH"[t] + str(q[t]) for t in range(k)) + ")"
print("acceptable families:", len(fams))
for q in fams:
    print("  ", name(q))
bad = 0; cnt = 0
for r in range(0, n + 1):
    for M in itertools.combinations(fams, r):
        if any(len({f[t] for f in M}) < r for t in range(k)):
            continue
        cnt += 1
        part = {(t, f[t]): f[(t + 1) % k] for f in M for t in range(k)}
        blk = None
        for q in fams:
            if all((t, q[t]) not in part or rank[(t, q[t], q[(t + 1) % k])] < rank[(t, q[t], part[(t, q[t])])] for t in range(k)):
                blk = q; break
        print(f"M{cnt}: {' '.join(name(f) for f in M) or 'empty'}  blocked by {name(blk) if blk else 'NONE'}")
        bad += blk is None
print(f"matchings={cnt} unblocked={bad}")
sys.exit(1 if bad else 0)
