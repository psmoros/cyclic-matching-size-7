#!/usr/bin/env python3
"""Package checker for the lead result K6CORE of V3R1T4S charter quarry Q35 (cyclic three-sided stable matching).
Python 3.8+ standard library only, offline, no SAT solver. Run from the package folder:
    python3 verify-it-yourself/check.py
Last line PASS or FAIL. Written for the package from claim/CLAIM.md, claim/coverage.md and the format notes in
claim/cubes/README.md; it shares no code with the authors' scripts. Checks, in order:
 1. sha256 of every file in object/ against verify-it-yourself/object_sha256.txt (no missing or extra files);
 2. object/SHA256SUMS (byte copy of the claim folder's manifest; its sha256 gives the package id): every object file
    that is a byte copy of a claim file has the hash listed there; every listed claim file is shipped or appears in
    object/LARGE_FILES.md with the same sha256; the two publication copies name the right original hash;
 3. census class representatives K3_00, K3_01, K3_02 (CLAIM.md definitions 3 and 5): 9 non-empty lists, 16 entries,
    reduced, no weakly stable matching (brute force over all matchings of the incomplete instance), every one-entry
    deletion has one, orbit of 648 distinct images under relabelling within genders and gender rotation (trivial
    automorphism group), the three orbits disjoint; the kernel-census copies are list for list the same; Lerner's
    kernel (cubes/lerner_kernel_fig8.cyc3) lies in the orbit of K3_01; the 3 small check3dsm proofs refute their CNFs
    (reverse unit propagation);
 4. the cores of the base skeletons are the class representatives, and for each class the allowed irrelevant-edge
    sets (coverage.md step 3) are recomputed from all 2^11 subsets: 6 allowed sets, 2 maximal, equal to the cubes'
    "S" fields;
 5. each cube's chains are exactly the constraints (c1), (c2), (c3) of coverage.md step 4 plus the three symmetry
    sorts of step 5 (compared as sets of 'agent prefers a to b' pairs), on the all-free size-6 skeleton;
 6. each of the 6 cube CNFs is regenerated from its skeleton, cube definition and matching list (the encoding of
    coverage.md step 6, with the variable, clause and auxiliary order of code/cert.py, re-implemented here), and its
    sha256 is compared with cubes/cubes_all.tsv, cubes/README.md and the CERT lines in cubes/verdicts/ (variables,
    clauses and matchings too).
Optional (V3R1T4S_K6CORE_FILES = a folder holding the files of object/LARGE_FILES.md at the same claim-relative
paths, e.g. the claim folder): their sizes and sha256, and each gzipped cube CNF equal to the regenerated one.
Everything else (drat-trim on the cube proofs, the exhaustive census, the SAT census, the second encoder, the written
argument) is printed as NOT CHECKED."""
import gzip, hashlib, itertools, json, os, re, sys

OBJ = "object"
PKG_ID_HEX = "33f3b5af"          # first 8 hex of sha256(object/SHA256SUMS) = last part of the package id
NOT_BYTE_COPIES = {"LARGE_FILES.md", "PACKAGE_NOTES.md", "code/cert.py", "code/replay.py"}
fails = 0


def report(ok, msg):
    global fails
    print(("OK       " if ok else "FAIL     ") + msg, flush=True)
    if not ok:
        fails += 1
    return ok


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha(p):
    with open(p, "rb") as fh:
        return sha_bytes(fh.read())


def op(*parts):
    return os.path.join(OBJ, *parts)


def finish():
    print("failures: %d" % fails)
    print("PASS" if fails == 0 else "FAIL")
    sys.exit(0 if fails == 0 else 1)


def read_sums(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            ln = ln.rstrip("\n")
            if not ln.strip():
                continue
            m = re.match(r"^([0-9a-f]{64}) [ *](.+)$", ln)
            if not m:
                raise ValueError("bad manifest line: " + ln[:80])
            out[m.group(2)] = m.group(1)
    return out


# ---------------------------------------------------------------- 1. object hashes
try:
    table = read_sums(os.path.join("verify-it-yourself", "object_sha256.txt"))
except (OSError, ValueError) as e:
    report(False, "verify-it-yourself/object_sha256.txt unreadable: %s" % e)
    finish()
present = set()
for root, dirs, fs in os.walk(OBJ):
    dirs.sort()
    for f in sorted(fs):
        present.add(os.path.relpath(os.path.join(root, f), OBJ).replace(os.sep, "/"))
for rel in sorted(present - set(table)):
    report(False, "extra file object/%s (not in the manifest)" % rel)
nbad = 0
for rel in sorted(table):
    p = op(*rel.split("/"))
    good = os.path.isfile(p) and sha(p) == table[rel]
    if not good:
        report(False, "sha256 object/%s" % rel)
        nbad += 1
report(nbad == 0 and present == set(table),
       "sha256 of all %d object files equal verify-it-yourself/object_sha256.txt" % len(table))
if nbad or present != set(table):
    print("(object files differ from the manifest; the remaining checks still run)")

# ---------------------------------------------------------------- 2. claim manifest accounting
claim_sums = {}
large = {}
try:
    claim_sums = read_sums(op("SHA256SUMS"))
    report(sha(op("SHA256SUMS"))[:8] == PKG_ID_HEX,
           "object/SHA256SUMS (the claim folder's manifest, %d entries) has sha256 starting %s (the package id)"
           % (len(claim_sums), PKG_ID_HEX))
    with open(op("LARGE_FILES.md"), encoding="utf-8") as fh:
        for ln in fh:
            m = re.match(r"^- (\S+)\s+(\d+)\s+([0-9a-f]{64})\b", ln.strip())
            if m:
                large[m.group(1)] = (int(m.group(2)), m.group(3))
    copies = sorted(r for r in present if r not in NOT_BYTE_COPIES and r != "SHA256SUMS")
    wrong = [r for r in copies if claim_sums.get(r) != sha(op(*r.split("/")))]
    for r in wrong:
        report(False, "object/%s is not the byte copy listed in object/SHA256SUMS" % r)
    report(not wrong, "%d object files are byte copies of the claim files listed in object/SHA256SUMS" % len(copies))
    missing = [r for r in claim_sums if r not in present and r not in large]
    lmis = [r for r in large if claim_sums.get(r) != large[r][1]]
    report(not missing and not lmis and len(large) > 0,
           "every claim file is shipped or listed in object/LARGE_FILES.md with its claim sha256 (%d listed)" % len(large))
    for r in missing[:10]:
        print("         unaccounted claim file: " + r)
    for r in lmis[:10]:
        print("         LARGE_FILES.md entry not matching the claim manifest: " + r)
    for r in ("code/cert.py", "code/replay.py"):
        with open(op(*r.split("/")), encoding="utf-8") as fh:
            head = fh.read(1500)
        report(claim_sums.get(r, "?") in head and "PUBLICATION COPY" in head and "WORKSPACE" in head,
               "object/%s is a disclosed publication copy naming the original's sha256 %s"
               % (r, claim_sums.get(r, "?")[:16]))
except (OSError, ValueError) as e:
    report(False, "claim manifest accounting: %s" % e)


# ---------------------------------------------------------------- helpers: instances
def parse_lists(path):
    """CYC3 / skeleton format: '#' comments; n; then 3n lines (men, women, dogs), '-' = empty list."""
    rows = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            s = raw.split("#", 1)[0].strip()
            if s:
                rows.append([] if s == "-" else [int(t) for t in s.split()])
    if not rows or len(rows[0]) != 1:
        raise ValueError("first line must be n")
    n = rows[0][0]
    if len(rows) != 1 + 3 * n:
        raise ValueError("expected %d lists, found %d" % (3 * n, len(rows) - 1))
    L = [rows[1 + g * n:1 + (g + 1) * n] for g in range(3)]
    for g in range(3):
        for lst in L[g]:
            if len(set(lst)) != len(lst) or any(not 0 <= a < n for a in lst):
                raise ValueError("list with a repeated or out-of-range entry")
    return n, L


def families(L, n):
    return [(m, w, d) for m in range(n) for w in L[0][m] for d in L[1][w] if m in L[2][d]]


def has_weakly_stable(L, n):
    """Definition 3 (incomplete lists): a set of disjoint families with no blocking family."""
    F = families(L, n)
    rank = [[{a: k for k, a in enumerate(L[g][i])} for i in range(n)] for g in range(3)]

    def stable(M):
        part = [dict(), dict(), dict()]
        for (m, w, d) in M:
            part[0][m], part[1][w], part[2][d] = w, d, m
        for t in F:
            if t in M:
                continue
            m, w, d = t
            if all(i not in part[g] or rank[g][i][x] < rank[g][i][part[g][i]]
                   for g, i, x in ((0, m, w), (1, w, d), (2, d, m))):
                return False
        return True

    def rec(k, M, used):
        if stable(M):
            return True
        for j in range(k, len(F)):
            m, w, d = F[j]
            if (0, m) in used or (1, w) in used or (2, d) in used:
                continue
            if rec(j + 1, M + [F[j]], used | {(0, m), (1, w), (2, d)}):
                return True
        return False

    # every matching is visited once (subsets of pairwise disjoint families, in index order)
    return rec(0, [], frozenset())


def reduced(L, n):
    F = families(L, n)
    used = set()
    for (m, w, d) in F:
        used.update({(0, m, w), (1, w, d), (2, d, m)})
    return all((g, i, x) in used for g in range(3) for i in range(n) for x in L[g][i])


def image(L, r, p):
    """Gender rotation by r (gender g -> g+r) and relabelling p[h] of the agents of (new) gender h."""
    n = len(L[0])
    new = [[None] * n for _ in range(3)]
    for g in range(3):
        h = (g + r) % 3
        for i in range(n):
            new[h][p[h][i]] = tuple(p[(h + 1) % 3][a] for a in L[g][i])
    return tuple(tuple(x) for x in new)


def orbit(L):
    perms = list(itertools.permutations(range(len(L[0]))))
    return [image(L, r, (p0, p1, p2)) for r in range(3) for p0 in perms for p1 in perms for p2 in perms]


# ---------------------------------------------------------------- 3. census classes
CLASSES = ("K3_00", "K3_01", "K3_02")
reps = {}
try:
    orbits = {}
    for c in CLASSES:
        n, L = parse_lists(op("census", "result", c + ".cyc3"))
        n2, L2 = parse_lists(op("census", "kernel_census_classes", c + ".cyc3"))
        reps[c] = L
        entries = sum(len(x) for g in range(3) for x in L[g])
        dels_ok = 0
        for g in range(3):
            for i in range(n):
                for k in range(len(L[g][i])):
                    L3 = [[list(x) for x in L[h]] for h in range(3)]
                    del L3[g][i][k]
                    dels_ok += has_weakly_stable(L3, n)
        orb = orbit(L)
        orbits[c] = set(orb)
        report(n == 3 and n2 == 3 and L2 == L and entries == 16 and all(L[g][i] for g in range(3) for i in range(3))
               and reduced(L, n) and not has_weakly_stable(L, n) and dels_ok == 16 and len(orbits[c]) == 648,
               "class %s: 16 entries, 9 non-empty lists, reduced, no weakly stable matching, all 16 one-entry deletions "
               "have one, orbit 648 (trivial automorphisms), kernel-census copy identical" % c)
    report(all(not (orbits[a] & orbits[b]) for a, b in itertools.combinations(CLASSES, 2)),
           "the orbits of K3_00, K3_01, K3_02 are pairwise disjoint (3 distinct classes)")
    nf, LF = parse_lists(op("cubes", "lerner_kernel_fig8.cyc3"))
    report(nf == 3 and image(LF, 0, ((0, 1, 2),) * 3) in orbits["K3_01"],
           "Lerner's kernel cubes/lerner_kernel_fig8.cyc3 is in the orbit of K3_01")
except (OSError, ValueError, KeyError) as e:
    report(False, "census classes: %s" % e)


def rup_refutes(nvars, clauses, lemmas):
    """Reverse-unit-propagation check of a DRUP proof (deletions ignored, which keeps the check sound). Small inputs."""
    db = [list(c) for c in clauses]

    def propagate(assign):
        changed = True
        while changed:
            changed = False
            for c in db:
                unassigned, sat = [], False
                for l in c:
                    v = assign.get(abs(l))
                    if v is None:
                        unassigned.append(l)
                    elif (v and l > 0) or (not v and l < 0):
                        sat = True
                        break
                if sat:
                    continue
                if not unassigned:
                    return True
                if len(unassigned) == 1:
                    l = unassigned[0]
                    assign[abs(l)] = l > 0
                    changed = True
        return False

    for k, c in enumerate(lemmas):
        assign = {}
        clash = False
        for l in c:
            if assign.get(abs(l)) == (l > 0):
                clash = True
            assign[abs(l)] = l < 0
        if not clash and not propagate(assign):
            return False, k
        if not c:
            return True, k + 1
        db.append(list(c))
    return False, len(lemmas)


def read_dimacs(path):
    nv, cls, cur = 0, [], []
    with open(path) as fh:
        for ln in fh:
            t = ln.split()
            if not t or t[0] == "c":
                continue
            if t[0] == "p":
                nv = int(t[2])
                continue
            for x in t:
                v = int(x)
                if v == 0:
                    cls.append(cur)
                    cur = []
                else:
                    cur.append(v)
    return nv, cls


def read_drup(path):
    out = []
    with open(path) as fh:
        for ln in fh:
            t = ln.split()
            if not t or t[0] in ("c", "d"):
                continue
            out.append([int(x) for x in t[:-1]])
    return out


try:
    for c in CLASSES:
        d = op("census", "result", "proof_" + c)
        nv, cls = read_dimacs(os.path.join(d, "instance.cnf"))
        ok, k = rup_refutes(nv, cls, read_drup(os.path.join(d, "instance.drat")))
        report(ok, "census/result/proof_%s: the DRUP proof refutes instance.cnf by reverse unit propagation (%d lemmas)"
               % (c, k))
except (OSError, ValueError) as e:
    report(False, "census proofs: %s" % e)

# ---------------------------------------------------------------- 4./5. irrelevant edges and cube chains
FAMILY = {"CORE6_H": ("kernel_only_n6.skel", "K3_01"), "CORE6_K3_00": ("k6_K3_00.skel", "K3_00"),
          "CORE6_K3_02": ("k6_K3_02.skel", "K3_02")}
cubes = {}


def core_of(path):
    n, L = parse_lists(path)
    ok = n == 6 and all(not L[g][i] for g in range(3) for i in range(3, 6)) and \
        all(a < 3 for g in range(3) for i in range(3) for a in L[g][i])
    return ok, [[list(L[g][i]) for i in range(3)] for g in range(3)]


def allowed_sets(X):
    nonlist = [(g, i, x) for g in range(3) for i in range(3) for x in range(3) if x not in X[g][i]]
    base = {(g, i, x) for g in range(3) for i in range(3) for x in X[g][i]}
    allowed = []
    for mask in range(1 << len(nonlist)):
        S = frozenset(e for k, e in enumerate(nonlist) if mask >> k & 1)
        E = base | S
        inside = set()
        for m in range(3):
            for w in range(3):
                for d in range(3):
                    if (0, m, w) in E and (1, w, d) in E and (2, d, m) in E:
                        inside.update({(0, m, w), (1, w, d), (2, d, m)})
        if not (S & inside):
            allowed.append(S)
    maximal = [S for S in allowed if not any(S < T for T in allowed)]
    return nonlist, allowed, maximal


def expected_pairs(X, nonlist, S):
    P = set()
    for g in range(3):
        for i in range(3):
            Xa = X[g][i]
            last = Xa[-1]
            P.update((g, i, a, b) for a, b in zip(Xa, Xa[1:]))           # (c1)
            P.update((g, i, last, f) for f in (3, 4, 5))                  # (c2)
            P.update((g, i, last, x) for (h, j, x) in nonlist if (h, j) == (g, i) and (h, j, x) not in S)  # (c3)
    for g in range(3):                                                    # step 5 sorts on agent 0 of each gender
        P.update({(g, 0, 3, 4), (g, 0, 4, 5)})
    return P


try:
    for fam, (skel, cls) in FAMILY.items():
        ok, X = core_of(op("cubes", skel))
        if cls == "K3_01":
            nf, LF = parse_lists(op("cubes", "lerner_kernel_fig8.cyc3"))
            same = X == [[list(x) for x in LF[g]] for g in range(3)]
            what = "cubes/lerner_kernel_fig8.cyc3 (class K3_01)"
        else:
            same = X == [[list(x) for x in reps[cls][g]] for g in range(3)]
            what = "census/result/%s.cyc3" % cls
        report(ok and same, "cubes/%s: core on agents 0..2 equals %s, agents 3..5 free" % (skel, what))
        nonlist, allowed, maximal = allowed_sets(X)
        lines = []
        with open(op("cubes", fam + ".jsonl"), encoding="utf-8") as fh:
            for ln in fh:
                if ln.strip():
                    lines.append(json.loads(ln))
        for cb in lines:
            cubes[cb["name"]] = cb
        fileS = sorted(sorted(tuple(e) for e in cb["S"]) for cb in lines)
        report(len(nonlist) == 11 and len(allowed) == 6 and len(maximal) == 2 and
               fileS == sorted(sorted(S) for S in maximal) and len(lines) == 2,
               "%s: 11 non-list core edges, %d allowed irrelevant-edge sets, maximal %s = the S fields of its 2 cubes"
               % (fam, len(allowed), [sorted(S) for S in maximal]))
        nskel, Lskel = parse_lists(op("cubes", fam + ".skel"))
        for cb in lines:
            got = set()
            for g, i, chain in cb["chains"]:
                got.update((g, i, a, b) for a, b in zip(chain, chain[1:]))
            exp = expected_pairs(X, nonlist, frozenset(tuple(e) for e in cb["S"]))
            report(nskel == 6 and all(not x for g in range(3) for x in Lskel[g]) and cb.get("nosym") is True
                   and not cb.get("clauses") and len(cb["chains"]) == 45 and got == exp,
                   "%s: 45 chains = exactly (c1), (c2), (c3) for its S and the 3 symmetry sorts (%d pair constraints); "
                   "skeleton cubes/%s.skel all free, n = 6" % (cb["name"], len(exp), fam))
except (OSError, ValueError, KeyError) as e:
    report(False, "cube constraints: %s" % e)


# ---------------------------------------------------------------- 6. CNF regeneration
class CubeCNF:
    """The cube CNF of coverage.md step 6, in the order of code/cert.py (so that the sha256 can be compared)."""

    def __init__(self, n, pre):
        self.n = n
        self.pos = [[{a: k for k, a in enumerate(pre[g][i])} for i in range(n)] for g in range(3)]
        self.var = {}
        self.nv = 0
        self.cls = []
        self.aux = {}
        for g in range(3):
            for i in range(n):
                tail = [a for a in range(n) if a not in self.pos[g][i]]
                for a, b in itertools.combinations(tail, 2):
                    self.nv += 1
                    self.var[(g, i, a, b)] = self.nv
                for a, b, c in itertools.combinations(tail, 3):    # no 3-cycle: strict total orders only
                    ab, bc, ac = self.var[(g, i, a, b)], self.var[(g, i, b, c)], self.var[(g, i, a, c)]
                    self.cls.append([-ab, -bc, ac])
                    self.cls.append([ab, bc, -ac])

    def pref(self, g, i, a, b):
        if a == b:
            return False
        P = self.pos[g][i]
        if a in P or b in P:
            if a in P and b in P:
                return P[a] < P[b]
            return a in P
        return self.var[(g, i, a, b)] if a < b else -self.var[(g, i, b, a)]

    def chain(self, g, i, ch):
        for a, b in zip(ch, ch[1:]):
            l = self.pref(g, i, a, b)
            if l is True:
                continue
            self.cls.append([] if l is False else [l])

    def cut(self, sig, tau):
        """Clause 'some triple blocks the perfect matching (m, sig[m], tau[sig[m]])'. Returns False if trivial."""
        n = self.n
        man_of_dog = [0] * n
        for m in range(n):
            man_of_dog[tau[sig[m]]] = m
        disj, seen = [], set()
        for m in range(n):
            for w in range(n):
                l1 = self.pref(0, m, w, sig[m])
                if l1 is False:
                    continue
                for d in range(n):
                    l2 = self.pref(1, w, d, tau[w])
                    if l2 is False:
                        continue
                    l3 = self.pref(2, d, m, man_of_dog[d])
                    if l3 is False:
                        continue
                    conj = sorted({l for l in (l1, l2, l3) if l is not True})
                    if not conj:
                        return False
                    if len(conj) == 1:
                        lit = conj[0]
                    else:
                        lit = self.aux.get(tuple(conj))
                        if lit is None:
                            self.nv += 1
                            lit = self.nv
                            self.aux[tuple(conj)] = lit
                            self.cls.extend([-lit, l] for l in conj)
                    if lit not in seen:
                        seen.add(lit)
                        disj.append(lit)
        self.cls.append(disj)
        return True

    def dimacs(self):
        out = ["p cnf %d %d\n" % (self.nv, len(self.cls))]
        out.extend(" ".join(map(str, c)) + " 0\n" for c in self.cls)
        return "".join(out).encode()


def read_mlist(path, n):
    opener = gzip.open if path.endswith(".gz") else open
    M = []
    with opener(path, "rt") as fh:
        for raw in fh:
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            left, right = s.split("|")
            sig, tau = [int(t) for t in left.split()], [int(t) for t in right.split()]
            if sorted(sig) != list(range(n)) or sorted(tau) != list(range(n)):
                raise ValueError("not a perfect matching: " + s[:60])
            M.append((sig, tau))
    return M


cert_lines = {}
readme_rows = {}
regenerated = {}
try:
    for f in sorted(os.listdir(op("cubes", "verdicts"))):
        if f.startswith("cert_CORE6_"):
            with open(op("cubes", "verdicts", f), encoding="utf-8") as fh:
                for ln in fh:
                    if ln.startswith("CERT "):
                        r = json.loads(ln[5:])
                        cert_lines[r["cube"]] = r
    with open(op("cubes", "README.md"), encoding="utf-8") as fh:
        for ln in fh:
            m = re.match(r"^\| (CORE6_\w+) \| .* \| \S+\.mlist\.gz \((\d+)\) \| \S+, ([0-9a-f]{64}) \|", ln)
            if m:
                readme_rows[m.group(1)] = (int(m.group(2)), m.group(3))
    rows = []
    with open(op("cubes", "cubes_all.tsv"), encoding="utf-8") as fh:
        for ln in fh:
            if ln.strip() and not ln.startswith("#"):
                rows.append(ln.rstrip("\n").split("\t"))
    report(len(rows) == 6 and sorted(r[0] for r in rows) == sorted(cubes),
           "cubes/cubes_all.tsv lists the 6 cubes of the 3 cube files")
    for name, skel, cubespec, mlist, want in rows:
        n, pre = parse_lists(op(*skel.split("/")))
        cfile, cname = cubespec.rsplit(":", 1)
        cb = cubes[cname]
        mpath = op(*mlist.split("/"))
        if not os.path.exists(mpath) and os.path.exists(mpath + ".gz"):
            mpath += ".gz"
        M = read_mlist(mpath, n)
        E = CubeCNF(n, pre)
        if cb.get("nosym") is not True:
            raise ValueError("cube %s lacks nosym (this checker only handles cubes that carry their own sorts)" % cname)
        for g, i, ch in cb["chains"]:
            E.chain(g, i, ch)
        triv = sum(not E.cut(sig, tau) for sig, tau in M)
        data = E.dimacs()
        h = sha_bytes(data)
        regenerated[name] = data
        cl = cert_lines.get(name, {})
        rr = readme_rows.get(name, (None, None))
        report(name == cname and h == want and rr == (len(M), h) and cl.get("cnf_sha256") == h
               and cl.get("vars") == E.nv and cl.get("clauses") == len(E.cls) and cl.get("matchings") == len(M)
               and triv == 0,
               "%s: CNF regenerated from %s + %s + %s: %d matchings, %d vars, %d clauses, sha256 %s... = cubes_all.tsv, "
               "cubes/README.md and the CERT line" % (name, skel, cubespec, os.path.basename(mpath), len(M), E.nv,
                                                      len(E.cls), h[:16]))
        print("RECORDED  %s: the CERT line records solver_sat=%s, drat_trim=%r (not re-run here)"
              % (name, cl.get("solver_sat"), cl.get("drat_trim")), flush=True)
except (OSError, ValueError, KeyError, IndexError) as e:
    report(False, "cube CNF regeneration: %s" % e)

# ---------------------------------------------------------------- optional: large files
lf = os.environ.get("V3R1T4S_K6CORE_FILES")
if lf:
    for rel in sorted(large):
        size, h = large[rel]
        p = os.path.join(lf, *rel.split("/"))
        good = os.path.isfile(p) and os.path.getsize(p) == size and sha(p) == h
        msg = "large file %s: size and sha256" % rel
        m = re.match(r"^cubes/(CORE6_\w+)/\1\.cnf\.gz$", rel)
        if good and m and m.group(1) in regenerated:
            with gzip.open(p, "rb") as fh:
                good = fh.read() == regenerated[m.group(1)]
            msg += "; uncompressed CNF byte-identical to the regenerated one"
        report(good, msg)
else:
    for rel in sorted(large):
        print("NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): " + rel)

print("NOT CHECKED (needs drat-trim and the cube proofs, none of which is shipped: 3 are in the claim folder, listed in "
      "object/LARGE_FILES.md, and all 6 have their sha256 in cubes/README.md; any proof can be regenerated with a SAT "
      "solver): UNSAT of the 6 cube CNFs, object/REPRODUCE.md steps C and D1")
print("NOT CHECKED (needs a C compiler): the exhaustive census of all 2^27 size-3 edge sets and the orbit count, "
      "object/REPRODUCE.md steps A1 and A4; this script checks only the 3 class representatives")
print("NOT CHECKED (needs python-sat and drat-trim): the SAT census per entry count, object/REPRODUCE.md step A2 "
      "(its CNFs, kept proofs and verdict lines are shipped in object/census/out/sat/ and hashed above)")
print("NOT CHECKED (needs python-sat): the second encoder, object/REPRODUCE.md step D2")
print("NOT CHECKED (author code, not run here): the randomized cover self-test, object/REPRODUCE.md step E")
print("NOT CHECKED (a written argument, read it): coverage.md steps 1, 2 and 5 (finding the core, relabelling, sorts)")
finish()
