#!/usr/bin/env python3
"""Breaker's independent clause-family audit of an E1 CNF (written from PROOFS.md E1 only).
usage: audit_cnf.py CNF_GZ K CASE(3k|c2)
Classifies EVERY clause into E1-a (transitivity, listed-before-unlisted), E1-b (top units), E1-c (third-agent clause),
E1-d (definitions S->L, S->r, B->s), E1-e (matching cut, checked EXACTLY against my own recomputation of the cut for
the decoded mu). Anything else is reported as UNEXPLAINED.
"""
import sys, gzip
from itertools import product, permutations
from collections import Counter, defaultdict

gz, K, CASE = sys.argv[1], int(sys.argv[2]), sys.argv[3]
N = 3
NL = 9 * K
NR = 9 * K
PAIRS = {(0, 1): 0, (0, 2): 1, (1, 2): 2}

def Lv(t, i, x):
    return 9 * t + 3 * i + x + 1

def r(t, i, x, y):
    assert x != y
    if x < y:
        return NL + 1 + 3 * (3 * t + i) + PAIRS[(x, y)]
    return -(NL + 1 + 3 * (3 * t + i) + PAIRS[(y, x)])

def decL(v):
    v -= 1
    return v // 9, (v % 9) // 3, v % 3

def decR(lit):
    v = abs(lit) - NL - 1
    a, p = divmod(v, 3)
    t, i = divmod(a, 3)
    x, y = [k for k, val in PAIRS.items() if val == p][0]
    if lit > 0:
        return t, i, x, y
    return t, i, y, x

def isL(v):
    return 1 <= v <= NL

def isR(v):
    return NL < v <= NL + NR

def read_clauses():
    with gzip.open(gz, 'rt') as fh:
        cur = []
        for ln in fh:
            if ln[0] in 'cp':
                if ln[0] == 'p':
                    h = ln.split()
                    read_clauses.hdr = (int(h[2]), int(h[3]))
                continue
            for tok in ln.split():
                x = int(tok)
                if x == 0:
                    yield cur
                    cur = []
                else:
                    cur.append(x)
        assert not cur

# expected small families
tops = {}
for t in range(K):
    for i in range(N):
        if CASE == '3k':
            tops[(t, i)] = i if t < K - 1 else (i + 1) % 3
        elif i < 2:
            tops[(t, i)] = i if t < K - 1 else 1 - i
exp_units = Counter()
for (t, i), x in tops.items():
    exp_units[Lv(t, i, x)] += 1
    for y in range(N):
        if y != x:
            exp_units[r(t, i, x, y)] += 1
exp_trans = set()
exp_lbu = set()
for t in range(K):
    for i in range(N):
        for x, y, z in permutations(range(N), 3):
            exp_trans.add(frozenset([-r(t, i, x, y), -r(t, i, y, z), r(t, i, x, z)]))
        for x in range(N):
            for y in range(N):
                if x != y:
                    exp_lbu.add(frozenset([-Lv(t, i, x), Lv(t, i, y), r(t, i, x, y)]))
exp_c = frozenset(l for t in range(K) for l in (-Lv(t, 2, 2), -r(t, 2, 2, 0), -r(t, 2, 2, 1)))

# pass 1
defs = defaultdict(list)
units = Counter()
trans = Counter()
lbu = Counter()
cclause = 0
long_count = 0
unexplained = []
nclauses = 0
maxvar = 0
for c in read_clauses():
    nclauses += 1
    maxvar = max(maxvar, max(abs(x) for x in c))
    negaux = [x for x in c if x < 0 and -x > NL + NR]
    if len(c) == 2 and len(negaux) == 1:
        v = -negaux[0]
        o = c[0] if c[1] == negaux[0] else c[1]
        defs[v].append(o)
        continue
    if len(c) == 1:
        units[c[0]] += 1
        continue
    s = frozenset(c)
    if len(c) == 3 and len(s) == 3 and all(abs(x) <= NL + NR for x in c):
        if s in exp_trans:
            trans[s] += 1
            continue
        if s in exp_lbu:
            lbu[s] += 1
            continue
    if CASE == 'c2' and s == exp_c and len(c) == len(exp_c):
        cclause += 1
        continue
    if any(x > NL + NR for x in c) or (c and all(x < 0 and isL(-x) for x in c)):
        long_count += 1
        continue
    unexplained.append(c)
print('header', read_clauses.hdr, 'clauses_read', nclauses, 'maxvar', maxvar)

# decode aux vars
Sdec = {}
bad_defs = []
for v, lits in defs.items():
    if len(lits) == 2 and sum(1 for l in lits if l > 0 and isL(l)) == 1 and sum(1 for l in lits if isR(abs(l))) == 1:
        lL = [l for l in lits if l > 0 and isL(l)][0]
        lr = [l for l in lits if isR(abs(l))][0]
        t, i, x = decL(lL)
        t2, i2, x2, y2 = decR(lr)
        if (t, i, x) == (t2, i2, x2):
            Sdec[v] = (t, i, x, y2)
            continue
    # B candidates later
Bdec = {}
for v, lits in defs.items():
    if v in Sdec:
        continue
    conj = {}
    ok = True
    for l in lits:
        if l > 0 and isL(l):
            t, i, x = decL(l)
            part = None
        elif l > 0 and l in Sdec:
            t, i, x, part = Sdec[l]
        else:
            ok = False
            break
        if t in conj:
            ok = False
            break
        conj[t] = (i, x, part)
    if ok and len(conj) == K and all(conj[t][1] == conj[(t + 1) % K][0] for t in range(K)):
        q = tuple(conj[t][0] for t in range(K))
        part = tuple(conj[t][2] for t in range(K))
        Bdec[v] = (q, part)
    else:
        bad_defs.append((v, lits))
print('aux_defined', len(defs), 'S', len(Sdec), 'B', len(Bdec), 'bad_defs', len(bad_defs), bad_defs[:3])
print('units', sum(units.values()), 'expected', sum(exp_units.values()), 'units_equal', units == exp_units,
      'extra_units', [u for u in units if u not in exp_units][:5], 'missing', [u for u in exp_units if u not in units][:5])
print('trans distinct', len(trans), 'of', len(exp_trans), 'copies', sum(trans.values()))
print('lbu distinct', len(lbu), 'of', len(exp_lbu), 'copies', sum(lbu.values()))
print('E1-c clauses', cclause)
print('unexplained (pass1)', len(unexplained), [u[:12] for u in unexplained[:3]])

# pass 2: cuts
QS = list(product(range(N), repeat=K))
def expected_cut(mu):
    partner = {}
    for f in mu:
        for t in range(K):
            partner[(t, f[t])] = f[(t + 1) % K]
    neg = frozenset(-Lv(t, f[t], f[(t + 1) % K]) for f in mu for t in range(K))
    pos = set()
    for q in QS:
        if any(partner.get((t, q[t])) == q[(t + 1) % K] for t in range(K)):
            continue
        pos.add((q, tuple(partner.get((t, q[t])) for t in range(K))))
    return neg, pos

ncuts = 0
cut_bad = []
mus = Counter()
for c in read_clauses():
    negaux = [x for x in c if x < 0 and -x > NL + NR]
    if len(c) == 2 and len(negaux) == 1:
        continue
    if len(c) <= 1:
        continue
    s = frozenset(c)
    if len(c) == 3 and (s in exp_trans or s in exp_lbu):
        continue
    if CASE == 'c2' and s == exp_c:
        continue
    if not (any(x > NL + NR for x in c) or all(x < 0 and isL(-x) for x in c)):
        continue
    ncuts += 1
    negs = [x for x in c if x < 0]
    poss = [x for x in c if x > 0]
    problem = None
    if not all(isL(-x) for x in negs):
        problem = 'neg literal not L'
    elif not all(x in Bdec for x in poss):
        problem = 'pos literal not a decoded B'
    else:
        arcs = {}
        for x in negs:
            t, i, y = decL(-x)
            if (t, i) in arcs:
                problem = 'agent with two arcs'
                break
            arcs[(t, i)] = y
        mu = []
        if problem is None:
            used = set()
            for (t, i) in sorted(arcs):
                if t != 0:
                    continue
                f = [i]
                cur = (0, i)
                okc = True
                for tt in range(K):
                    if cur not in arcs:
                        okc = False
                        break
                    used.add(cur)
                    nxt = arcs[cur]
                    cur = ((tt + 1) % K, nxt)
                    if tt < K - 1:
                        f.append(nxt)
                if not okc or cur != (0, i):
                    problem = 'arcs do not close into k-tuples'
                    break
                mu.append(tuple(f))
            if problem is None and used != set(arcs):
                problem = 'stray arcs'
        if problem is None:
            neg, pos = expected_cut(mu)
            gotpos = [Bdec[x] for x in poss]
            if frozenset(negs) != neg or len(negs) != len(neg):
                problem = 'neg mismatch'
            elif set(gotpos) != pos:
                problem = 'pos mismatch: missing %d extra %d' % (len(pos - set(gotpos)), len(set(gotpos) - pos))
            elif len(gotpos) != len(set(gotpos)):
                problem = 'dup B in clause (harmless?)'
            else:
                mus[frozenset(mu)] += 1
    if problem:
        cut_bad.append((problem, c[:10]))
print('cuts', ncuts, 'long_count_pass1', long_count, 'cuts_ok', sum(mus.values()), 'distinct_mu', len(mus),
      'cut_problems', len(cut_bad), cut_bad[:3])
sizes = Counter(len(m) for m in mus)
print('mu size histogram', sorted(sizes.items()))
total_ok = (nclauses == read_clauses.hdr[1] and not bad_defs and units == exp_units and not unexplained and not cut_bad
            and (cclause == (1 if CASE == 'c2' else 0)))
expl = sum(len(l) for l in defs.values()) + sum(units.values()) + sum(trans.values()) + sum(lbu.values()) + cclause + ncuts
print('clauses explained', expl, 'of', nclauses)
print('AUDIT', 'OK' if total_ok and expl == nclauses else 'PROBLEM', gz.split('/')[-1], K, CASE)
