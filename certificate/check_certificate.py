#!/usr/bin/env python3
"""Certificate check for the size-7 instance (Python 3 standard library only, offline). Run: python3 check_certificate.py
 1. ../instance_n7.txt: first line n = 7, then 21 lists, each a permutation of 0..6
    (men over women, women over dogs, dogs over men, most preferred first);
 2. instance.cnf is exactly the stability formula of that instance, regenerated here from the definition
    (pair variables x[m,w] = 1+7m+w, y[w,d] = 50+7w+d, z[d,m] = 99+7d+m; at most one partner per agent and side;
    x[m,w] & y[w,d] -> z[d,m]; x[m,w] -> some y[w,.]; y[w,d] -> some z[d,.]; z[d,m] -> some x[m,.]; and for every
    triple (m,w,d): m's partner is w or better, or w's is d or better, or d's is m or better), compared as a set of
    clauses. Every weakly stable matching satisfies this formula, so if it is unsatisfiable there is none;
 3. instance.drat refutes the CNF: every lemma is checked by reverse unit propagation against the formula plus the
    earlier lemmas (deletions are ignored, which keeps the check sound), and the empty clause is reached.
The same proof file is accepted by drat-trim (https://github.com/marijnheule/drat-trim): drat-trim instance.cnf instance.drat"""
import itertools, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
fails = 0


def report(ok, msg):
    global fails
    print(("OK       " if ok else "FAIL     ") + msg)
    if not ok:
        fails += 1


def parse(path):
    rows = []
    for ln in open(path, encoding="utf-8"):
        ln = ln.split("#", 1)[0].split()
        if ln:
            rows.append([int(t) for t in ln])
    n = rows[0][0]
    L = rows[1:]
    ok = len(rows[0]) == 1 and len(L) == 3 * n and all(sorted(r) == list(range(n)) for r in L)
    return n, [L[0:n], L[n:2 * n], L[2 * n:3 * n]], ok


# 1. structure
try:
    n, lists, ok = parse(os.path.join(HERE, "..", "instance_n7.txt"))
except Exception as e:
    n, lists, ok = 0, None, False
report(ok and n == 7, "structure: n = 7, 21 complete strict lists")
if not (ok and n == 7):
    print("PASS" if fails == 0 else "FAIL")
    sys.exit(1)
rk = [[[0] * n for _ in range(n)] for _ in range(3)]
for g in range(3):
    for i in range(n):
        for pos, a in enumerate(lists[g][i]):
            rk[g][i][a] = pos

# 2. regenerate the CNF
X = lambda m, w: 1 + n * m + w
Y = lambda w, d: 1 + n * n + n * w + d
Z = lambda d, m: 1 + 2 * n * n + n * d + m
lit = (X, Y, Z)
cls = []
for g in range(3):
    for i in range(n):
        for a, b in itertools.combinations(range(n), 2):
            cls.append((-lit[g](i, a), -lit[g](i, b)))
    for j in range(n):
        for a, b in itertools.combinations(range(n), 2):
            cls.append((-lit[g](a, j), -lit[g](b, j)))
for m in range(n):
    for w in range(n):
        cls.append((-X(m, w),) + tuple(Y(w, d) for d in range(n)))
        for d in range(n):
            cls.append((-X(m, w), -Y(w, d), Z(d, m)))
for w in range(n):
    for d in range(n):
        cls.append((-Y(w, d),) + tuple(Z(d, m) for m in range(n)))
for d in range(n):
    for m in range(n):
        cls.append((-Z(d, m),) + tuple(X(m, w) for w in range(n)))
for m in range(n):
    for w in range(n):
        for d in range(n):
            c = [X(m, w2) for w2 in range(n) if rk[0][m][w2] <= rk[0][m][w]]
            c += [Y(w, d2) for d2 in range(n) if rk[1][w][d2] <= rk[1][w][d]]
            c += [Z(d, m2) for m2 in range(n) if rk[2][d][m2] <= rk[2][d][m]]
            cls.append(tuple(c))
mine = set(frozenset(c) for c in cls)
nv, filecls = 0, []
for ln in open(os.path.join(HERE, "instance.cnf")):
    t = ln.split()
    if not t or t[0] == "c":
        continue
    if t[0] == "p":
        nv = int(t[2])
        continue
    v = [int(x) for x in t]
    filecls.append(tuple(v[:-1]))
report(nv == 3 * n * n and len(filecls) == len(cls) and set(frozenset(c) for c in filecls) == mine,
       "instance.cnf equals the regenerated stability formula (%d clauses)" % len(cls))


# 3. reverse-unit-propagation check of the DRUP proof (two watched literals)
def rup_refutes(nvars, clauses, proof_lines):
    val = [0] * (nvars + 1)
    trail = []
    db = []
    watches = {}
    qhead = [0]

    def value(l):
        v = val[abs(l)]
        return v if l > 0 else -v

    def assign(l):
        val[abs(l)] = 1 if l > 0 else -1
        trail.append(l)

    def propagate():
        while qhead[0] < len(trail):
            p = trail[qhead[0]]
            qhead[0] += 1
            falselit = -p
            wl = watches.get(falselit, [])
            i = 0
            while i < len(wl):
                ci = wl[i]
                c = db[ci]
                if c[0] == falselit:
                    c[0], c[1] = c[1], c[0]
                other = c[0]
                if value(other) == 1:
                    i += 1
                    continue
                moved = False
                for k in range(2, len(c)):
                    if value(c[k]) != -1:
                        c[1], c[k] = c[k], c[1]
                        watches.setdefault(c[1], []).append(ci)
                        wl[i] = wl[-1]
                        wl.pop()
                        moved = True
                        break
                if moved:
                    continue
                if value(other) == -1:
                    return True
                assign(other)
                i += 1
        return False

    def add(c):
        """Add a clause at level 0; return True if level 0 becomes contradictory."""
        c = list(dict.fromkeys(c))
        if any(-l in c for l in c):
            return False
        nonfalse = [l for l in c if value(l) != -1]
        if not nonfalse:
            return True
        if len(c) == 1 or len(nonfalse) == 1:
            l = nonfalse[0]
            if len(c) >= 2:
                rest = [x for x in c if x != l]
                db.append([l] + rest)
                watches.setdefault(l, []).append(len(db) - 1)
                watches.setdefault(rest[0], []).append(len(db) - 1)
            if value(l) == 0:
                assign(l)
                return propagate()
            return False
        rest = [x for x in c if x not in nonfalse[:2]]
        db.append(nonfalse[:2] + rest)
        watches.setdefault(nonfalse[0], []).append(len(db) - 1)
        watches.setdefault(nonfalse[1], []).append(len(db) - 1)
        return False

    for c in clauses:
        if add(c):
            return True, 0
    checked = 0
    for c in proof_lines:
        t0 = len(trail)
        conflict = False
        for l in c:
            v = value(l)
            if v == 1:
                conflict = True
                break
            if v == 0:
                assign(-l)
        if not conflict:
            conflict = propagate()
        for l in trail[t0:]:
            val[abs(l)] = 0
        del trail[t0:]
        qhead[0] = t0
        if not conflict:
            return False, checked
        checked += 1
        if not c:
            return True, checked
        if add(c):
            return True, checked
    return False, checked


lemmas = []
for ln in open(os.path.join(HERE, "instance.drat")):
    t = ln.split()
    if not t or t[0] == "d" or t[0] == "c":
        continue
    lemmas.append([int(x) for x in t[:-1]])
ok, k = rup_refutes(nv, filecls, lemmas)
report(ok, "instance.drat: %d lemmas checked by reverse unit propagation, empty clause reached" % k)
print("PASS" if fails == 0 else "FAIL")
sys.exit(0 if fails == 0 else 1)
