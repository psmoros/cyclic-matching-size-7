#!/usr/bin/env python3
"""Transfer-monoid decision procedure for k-DSMI-CYC (Lam-Plaxton model, incomplete strict lists, weak stability),
fixed n agents per type, ALL cycle lengths k at once.  Written by lens k-n3 (stdlib only, shares no code with
kkernel.py / kcegar.py).

An instance with k types is a word w = a_0 a_1 ... a_{k-1}; letter a_t = the lists of the n agents of type t over the
n agents of type t+1 (mod k).  A matching is a set of agent-disjoint acceptable families; locally it is a partial
injection M_t (type t -> type t+1, pairs listed in a_t) with dom(M_t) = image(M_{t-1}) and M_{k-1} o ... o M_0 = identity
on dom(M_0).  Family q (q_t of type t) blocks iff for all t: q_{t+1} on q_t's list and (q_t unmatched or q_t ranks
q_{t+1} strictly above M_t(q_t)).  For fixed (w, M) the blocking families are the closed walks of the product of the
n x n Boolean matrices A(a_t, M_t)[x][y] = [q_t = x, q_{t+1} = y allowed]; one exists iff trace(A_0 ... A_{k-1}) != 0.

Summary of a word prefix and a choice of local pieces: (P, B), P = composed partial injection type 0 -> current type,
B = Boolean product.  S(w) = set of all summaries.  w has a weakly stable matching iff some (P, B) in S(w) has
P = identity on dom(P) and trace(B) = 0 ("good").
Domination: S1 >= S2 iff every (P, B2) in S2 has some (P, B1) in S1 with B1 <= B2 entrywise.  Appending a letter is
monotone for >=, and good is upward closed, so for the question "is there a word of length k with no good summary"
it suffices to keep the >=-minimal summary sets (R_{k+1} = Min(R_k . Sigma)); end-type relabelling acts on reachable
sets (k >= 1) and we store one canonical representative per orbit, checking all relabellings at the end.
R_{k+1} is a deterministic function of R_k, so once R_j = R_i (i < j) the sequence is periodic and every k is decided.
usage: tm.py N KMAX [--witness]
"""
import itertools, sys, time

N = int(sys.argv[1])
KMAX = int(sys.argv[2])
nb = N * N
FULL = (1 << nb) - 1

def bit(x, y):
    return 1 << (x * N + y)

def mult(A, B):
    C = 0
    for x in range(N):
        for y in range(N):
            if A & bit(x, y):
                # row y of B shifted into row x
                row = (B >> (y * N)) & ((1 << N) - 1)
                C |= row << (x * N)
    return C

MUL = [[mult(a, b) for b in range(1 << nb)] for a in range(1 << nb)]
IDM = sum(bit(x, x) for x in range(N))
def trace0(B):
    return (B & IDM) == 0

# partial injections type0 -> current as tuples
PIS = []
for img in itertools.product(range(-1, N), repeat=N):
    vals = [v for v in img if v >= 0]
    if len(vals) == len(set(vals)):
        PIS.append(img)
PIDX = {p: i for i, p in enumerate(PIS)}
NP = len(PIS)
PERMS = list(itertools.permutations(range(N)))
# end relabelling tables
def colperm(B, pi):
    C = 0
    for x in range(N):
        for y in range(N):
            if B & bit(x, y):
                C |= bit(x, pi[y])
    return C
CP = [[colperm(B, pi) for B in range(1 << nb)] for pi in PERMS]
PP = [[PIDX[tuple(pi[v] if v >= 0 else -1 for v in p)] for p in PIS] for pi in PERMS]
IMG = [frozenset(v for v in p if v >= 0) for p in PIS]
ISID = [all(v == x or v == -1 for x, v in enumerate(p)) for p in PIS]

# letters
LISTS = []
for r in range(N + 1):
    LISTS.extend(itertools.permutations(range(N), r))
def letter_pieces(letter):
    out = []
    for m in itertools.product(range(-1, N), repeat=N):
        vals = [v for v in m if v >= 0]
        if len(vals) != len(set(vals)):
            continue
        if any(v >= 0 and v not in letter[x] for x, v in enumerate(m)):
            continue
        A = 0
        for x in range(N):
            lst = letter[x]
            lim = len(lst) if m[x] < 0 else lst.index(m[x])
            for y in lst[:lim]:
                A |= bit(x, y)
        dom = frozenset(x for x in range(N) if m[x] >= 0)
        out.append((m, A, dom))
    return out
LETTERS = list(itertools.product(LISTS, repeat=N))

def lt_dominates(pa, pb):
    """letter with pieces pa dominates letter with pieces pb (same local injections, smaller matrices)."""
    da = {}
    for m, A, d in pa:
        da[m] = A
    for m, A, d in pb:
        if m not in da or (da[m] & ~A):
            return False
    return True

t0 = time.time()
PIECES = [letter_pieces(l) for l in LETTERS]
# letter reduction: keep letters that are minimal (all members of minimal equivalence classes kept -> closed under
# relabelling).  Group by arc set: a dominates b requires arcs(a) <= arcs(b) (empty piece) and pieces(b) <= pieces(a).
arcs = []
for pcs in PIECES:
    arcs.append([A for m, A, d in pcs if all(v < 0 for v in m)][0])
keep = []
idx_by_arcs = {}
for i, a in enumerate(arcs):
    idx_by_arcs.setdefault(a, []).append(i)
for i in range(len(LETTERS)):
    strict_below = False
    # candidates j with i dominating j: arcs(i) <= arcs(j) and every injection valid in j valid in i -> arcs(j) <= arcs(i)
    # on matched pairs only; just test j with arcs(j) >= arcs(i)
    for a, js in idx_by_arcs.items():
        if arcs[i] & ~a:
            continue
        for j in js:
            if j == i:
                continue
            if lt_dominates(PIECES[i], PIECES[j]) and not lt_dominates(PIECES[j], PIECES[i]):
                strict_below = True
                break
        if strict_below:
            break
    if not strict_below:
        keep.append(i)
print(f"N={N} letters={len(LETTERS)} kept_minimal={len(keep)} partial_inj={NP} prep_s={time.time()-t0:.1f}", flush=True)
SIG = [[(PIDX[tuple(range(N))] if False else None, m, A, d) for (m, A, d) in PIECES[i]] for i in keep]
SIGL = [LETTERS[i] for i in keep]
# piece tables: for each kept letter, dict dom -> list of (mtuple, A)
SIGD = []
for i in keep:
    dd = {}
    for m, A, d in PIECES[i]:
        dd.setdefault(d, []).append((m, A))
    SIGD.append(dd)

def compose(p, m):
    return PIDX[tuple(m[v] if v >= 0 else -1 for v in PIS[p])]

def reduce_set(elems):
    """elems: iterable of (pidx, B); keep minimal B per pidx."""
    byp = {}
    for p, B in elems:
        byp.setdefault(p, set()).add(B)
    out = []
    for p, Bs in byp.items():
        Bs = sorted(Bs, key=lambda b: bin(b).count('1'))
        mins = []
        for b in Bs:
            if any((c & ~b) == 0 for c in mins):
                continue
            mins.append(b)
        out.extend((p, b) for b in mins)
    return frozenset(out)

def canon(S):
    best = None; bk = None
    for k_, pi in enumerate(PERMS):
        T = tuple(sorted((PP[k_][p], CP[k_][B]) for p, B in S))
        if best is None or T < best:
            best = T; bk = k_
    return best, bk

def relab_last(word, k_):
    pi = PERMS[k_]
    return word[:-1] + (tuple(tuple(pi[y] for y in lst) for lst in word[-1]),)

def extend(S, li):
    dd = SIGD[li]
    new = []
    for p, B in S:
        for m, A in dd.get(IMG[p], ()):
            new.append((compose(p, m), MUL[B][A]))
    return reduce_set(new)

def good(S):
    for k_, pi in enumerate(PERMS):
        pass
    return None

def bad_relabels(S):
    """return list of permutation indices pi for which S^pi has no good summary."""
    res = []
    for k_ in range(len(PERMS)):
        ok = False
        for p, B in S:
            q = PP[k_][p]
            if ISID[q] and trace0(CP[k_][B]):
                ok = True
                break
        if not ok:
            res.append(k_)
    return res

def dominates(S1, S2):
    d = {}
    for p, B in S1:
        d.setdefault(p, []).append(B)
    for p, B in S2:
        if not any((c & ~B) == 0 for c in d.get(p, ())):
            return False
    return True

def minimize(cands):
    """cands: dict canonkey -> (S, witness). Deterministic: drop S if it strictly dominates another, or is equivalent
    to one with a smaller key."""
    keys = sorted(cands)
    sets = {k: cands[k][0] for k in keys}
    # index by sizes for speed: dominating set must have, for each p of S2, some p in S1 -> crude filter by P-support
    supp = {k: frozenset(p for p, B in sets[k]) for k in keys}
    out = {}
    for k1 in keys:
        S1 = sets[k1]
        drop = False
        for k2 in keys:
            if k2 == k1:
                continue
            if not supp[k2] <= supp[k1]:
                continue
            S2 = sets[k2]
            if dominates(S1, S2):
                if not dominates(S2, S1) or k2 < k1:
                    drop = True
                    break
        if not drop:
            out[k1] = cands[k1]
    return out

# initial: empty word
S0 = reduce_set((PIDX[tuple(x if x in D else -1 for x in range(N))], IDM)
                for r in range(N + 1) for D in itertools.combinations(range(N), r))
# length 1 words (k = 1): can't canonicalise S0 by end relabelling (start = end), so build R_1 directly
witness = "--witness" in sys.argv
R = {}
for li in range(len(SIGD)):
    S = extend(S0, li)
    c, bk = canon(S)
    if c not in R:
        R[c] = (frozenset(c), relab_last((SIGL[li],), bk))
R = minimize(R)
history = []
for k in range(1, KMAX + 1):
    nbad = 0
    wit = None
    for c, (S, w) in R.items():
        b = bad_relabels(S)
        if b:
            nbad += 1
            if wit is None:
                wit = (w, b[0])
    maxsz = max(len(S) for S, w in R.values())
    print(f"k={k} reduced_sets={len(R)} max_set_size={maxsz} bad_sets={nbad} t={time.time()-t0:.1f}", flush=True)
    if wit is not None:
        w, pk = wit
        lets = relab_last(w, pk)
        print("  BAD_WITNESS", repr(lets), flush=True)
    keyset = frozenset(R.keys())
    for j, (kk, ks) in enumerate(history):
        if ks == keyset:
            print(f"PERIODIC: R_{k} == R_{kk}; sequence repeats with period {k-kk} from k={kk}", flush=True)
            sys.exit(0)
    history.append((k, keyset))
    if k == KMAX:
        break
    cand = {}
    for c, (S, w) in R.items():
        for li in range(len(SIGD)):
            T = extend(S, li)
            ct, bk = canon(T)
            if ct not in cand:
                cand[ct] = (frozenset(ct), relab_last(w + (SIGL[li],), bk))
    R = minimize(cand)
print("KMAX reached without periodicity")
