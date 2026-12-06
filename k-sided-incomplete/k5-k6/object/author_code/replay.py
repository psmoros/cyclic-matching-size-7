#!/usr/bin/env python3
"""replay.py -- lens tm3-c: separately written replay (stdlib Python; shares no code with tmc.c) of a tmc run.

It reads the canonical dumps PREFIX_R0.txt .. PREFIX_R{J}.txt written by tmc and re-verifies, from scratch:
  (1) R_0 is the state of the empty word;
  (2) R_{t+1} = Min{ Ext(R, a) : R in R_t, a in ALPHA }  for t = 0 .. J-1 (exact equality of families);
  (3) the bad test for every k covered (mode full: R_t misses GOOD for t >= 1; modes c3k / c2: Ext(R, v) for the
      closing letters v);
  (4) optionally R_J == R_I (periodicity) for given I.
Representation here (different from tmc.c): a state is the frozenset of its MINIMAL summaries (P, B), P a tuple of
images (-1 = undefined), B a frozenset of pairs (x, y). Up-set inclusion U(X) <= U(Y) is tested as: every minimal
element of X is >= (same P, superset B) some minimal element of Y.
Dump format (tmc.c): one state per line, tokens "p.b", p = index of a partial injection in tmc's enumeration (c = 0 ..
(N+1)^N - 1, digit x of c in base N+1 minus 1 = image of x, injective ones kept in order of c), b = matrix bits,
bit x*N+y = entry (x,y). A last block p = |Pi| (needfam) is not supported here (runs without --needfam only).
usage: replay.py N MODE PREFIX J [I]
"""
import itertools, sys, time

N = int(sys.argv[1]); MODE = sys.argv[2]; PRE = sys.argv[3]; J = int(sys.argv[4])
I = int(sys.argv[5]) if len(sys.argv) > 5 else None
t0 = time.time()

PIS = []
for c in range((N + 1) ** N):
    img = []; cc = c
    for x in range(N):
        img.append(cc % (N + 1) - 1); cc //= (N + 1)
    v = [y for y in img if y >= 0]
    if len(v) == len(set(v)):
        PIS.append(tuple(img))

def dec_b(b):
    return frozenset((x, y) for x in range(N) for y in range(N) if b >> (x * N + y) & 1)

def parse(path):
    fam = set()
    for line in open(path):
        line = line.strip()
        if not line:
            fam.add(frozenset()); continue
        st = []
        for tok in line.split():
            p, b = tok.split('.')
            st.append((PIS[int(p)], dec_b(int(b))))
        fam.add(frozenset(st))
    return fam

def lists_all():
    out = []
    for r in range(N + 1):
        out.extend(itertools.permutations(range(N), r))
    return out
LISTS = lists_all()

def letter_ok(let, closing):
    first = [l[0] if l else None for l in let]
    if MODE == 'full':
        return True
    if MODE == 'c3k':
        return all(first[x] == ((x + 1) % N if closing else x) for x in range(N))
    if MODE == 'c2':
        return first[0] == (1 if closing else 0) and first[1] == (0 if closing else 1)
    raise SystemExit('bad mode')

ALPHA = [l for l in itertools.product(LISTS, repeat=N) if letter_ok(l, False)]
CLOSE = [l for l in itertools.product(LISTS, repeat=N) if letter_ok(l, True)] if MODE != 'full' else []

def pieces(let):
    """all (m, A): m partial injection (tuple) with listed pairs, A = set of pairs."""
    out = []
    for m in itertools.product(range(-1, N), repeat=N):
        v = [y for y in m if y >= 0]
        if len(v) != len(set(v)):
            continue
        if any(m[x] >= 0 and m[x] not in let[x] for x in range(N)):
            continue
        A = set()
        for x in range(N):
            L = let[x]
            cut = len(L) if m[x] < 0 else L.index(m[x])
            for y in L[:cut]:
                A.add((x, y))
        out.append((m, frozenset(A)))
    return out

PCS_A = [pieces(l) for l in ALPHA]
PCS_C = [pieces(l) for l in CLOSE]

def bmul(B, A):
    return frozenset((x, z) for (x, y) in B for (y2, z) in A if y == y2)

def minimal(elems):
    """minimal elements of a set of (P, B) under same-P, B subset."""
    byp = {}
    for P, B in elems:
        byp.setdefault(P, set()).add(B)
    out = []
    for P, Bs in byp.items():
        Bs = sorted(Bs, key=len)
        keep = []
        for B in Bs:
            if any(C <= B for C in keep):
                continue
            keep.append(B)
        out.extend((P, B) for B in keep)
    return frozenset(out)

def ext(state, pcs):
    new = []
    for P, B in state:
        im = set(y for y in P if y >= 0)
        for m, A in pcs:
            dom = set(x for x in range(N) if m[x] >= 0)
            if dom != im:
                continue
            P2 = tuple(m[y] if y >= 0 else -1 for y in P)
            new.append((P2, bmul(B, A)))
    return minimal(new)

def up_le(X, Y):
    """U(X) subset of U(Y)."""
    d = {}
    for P, B in Y:
        d.setdefault(P, []).append(B)
    return all(any(C <= B for C in d.get(P, ())) for P, B in X)

def is_good(state):
    for P, B in state:
        if all(P[x] in (-1, x) for x in range(N)) and all((x, x) not in B for x in range(N)):
            return True
    return False

def Min(family):
    fam = list(family)
    fam.sort(key=lambda s: sum(1 for _ in s))
    keep = []
    for X in fam:
        # X is dominated (removable) iff some other Y has U(Y) strictly inside U(X)
        dominated = False
        for Y in fam:
            if Y is X:
                continue
            if up_le(Y, X) and not up_le(X, Y):
                dominated = True; break
        if not dominated:
            keep.append(X)
    return set(keep)

ok = True
R = [parse(f"{PRE}_R{t}.txt") for t in range(J + 1)]
s0 = minimal([(tuple(x if (D >> x) & 1 else -1 for x in range(N)), frozenset((x, x) for x in range(N)))
              for D in range(1 << N)])
print(f"replay N={N} mode={MODE} alpha={len(ALPHA)} close={len(CLOSE)} J={J}", flush=True)
if R[0] != {s0}:
    print("R0 MISMATCH"); ok = False
for t in range(J):
    cand = set(ext(S, pc) for S in R[t] for pc in PCS_A)
    nxt = Min(cand)
    same = (nxt == R[t + 1])
    print(f"t={t} -> t+1={t+1}: |R_t|={len(R[t])} candidates={len(cand)} recomputed={len(nxt)} dump={len(R[t+1])} equal={same} t_s={time.time()-t0:.1f}", flush=True)
    ok &= same
for t in range(J + 1):
    if MODE == 'full':
        if t == 0:
            continue
        nb = sum(1 for S in R[t] if not is_good(S))
        print(f"bad test k={t}: bad_sets={nb}", flush=True)
    else:
        nb = sum(1 for S in R[t] for pc in PCS_C if not is_good(ext(S, pc)))
        print(f"bad test k={t+1}: bad_pairs={nb}", flush=True)
if I is not None:
    eq = (R[I] == R[J])
    print(f"periodicity R_{J} == R_{I}: {eq}", flush=True)
    ok &= eq
print("REPLAY_OK" if ok else "REPLAY_FAIL", f"t_s={time.time()-t0:.1f}")
