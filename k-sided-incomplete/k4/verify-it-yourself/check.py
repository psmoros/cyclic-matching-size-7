#!/usr/bin/env python3
"""Package checker for lead result KDSMI4 (V3R1T4S charter quarry Q35 lead; run 2026-12-02-1149, claim folder 2026-12-02-1349).
Written by the run's main session for the outbox package. Python 3.8+ standard library only, offline, no SAT solver.
Run from the package folder: python3 verify-it-yourself/check.py

Checks (each prints OK or FAIL; anything it cannot check prints NOT CHECKED):
 1. sha256 of every object/ file against verify-it-yourself/object_sha256.txt (nothing missing, nothing extra);
 2. every line of the claim manifest object/SHA256SUMS is accounted for: a byte copy in object/, a disclosed
    publication copy (object/PUBLICATION_COPIES.txt, original sha256), or a withheld file (object/WITHHELD.md, sha256);
 3. part (a): own enumeration (from the model in object/CLAIM.md) of all acceptable families and all matchings of
    k4dsmi_n4.ksm and its padfilled copy (expected 8 families, 22 matchings, 0 weakly stable) and of the positive
    control (7, 18, 2); every line of cert_table_k4n4.txt names a matching of the instance and a family that blocks it,
    and the table lists every matching once;
 4. part (b): the lifts lift_k5_n4.ksm .. lift_k8_n4.ksm equal the subdivision of PROOFS.md P2 built here, and each
    has 8 families, 22 matchings, 0 weakly stable;
 5. part (c): the count 946 = 1 + 81 + 648 + 216 of PROOFS.md P3 by brute force; the CNF object k4n3_sb.cnf.gz
    unpacks to the sha256 stated in CLAIM.md with header "p cnf 6882 28270".
NOT CHECKED here: the SAT solving and drat-trim runs (UNSAT of the CNF; the proofs are not shipped), the soundness
arguments P3-P6 (read object/PROOFS.md), and the subdivision lemma for k > 8 (a proof, PROOFS.md P2).
"""
import gzip, hashlib, itertools, os, re, sys

FAIL = []


def say(ok, msg):
    print(("OK   " if ok else "FAIL ") + msg)
    if not ok:
        FAIL.append(msg)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha(p):
    with open(p, "rb") as fh:
        return sha_bytes(fh.read())


O = "object"
V = "verify-it-yourself"

# 1. object hashes
want = {}
for ln in open(os.path.join(V, "object_sha256.txt"), encoding="utf-8"):
    if ln.strip():
        h, r = ln.rstrip("\n").split("  ", 1)
        want[r] = h
have = set()
for root, dirs, fs in os.walk(O):
    dirs.sort()
    for f in sorted(fs):
        have.add(os.path.relpath(os.path.join(root, f), O).replace(os.sep, "/"))
bad = [r for r in sorted(want) if r not in have or sha(os.path.join(O, r)) != want[r]]
extra = sorted(have - set(want))
say(not bad and not extra, "object hashes: %d files listed, %d mismatched or missing, %d extra" % (len(want), len(bad), len(extra)))
for r in bad[:10] + extra[:10]:
    print("     " + r)

# 2. claim manifest accounting
pub = {}
if os.path.exists(os.path.join(O, "PUBLICATION_COPIES.txt")):
    for ln in open(os.path.join(O, "PUBLICATION_COPIES.txt"), encoding="utf-8"):
        if ln.strip():
            h, r = ln.rstrip("\n").split("  ", 1)
            pub[r] = h
withheld = {}
for ln in open(os.path.join(O, "WITHHELD.md"), encoding="utf-8"):
    m = re.match(r"^- (\S+)  (\d+)  ([0-9a-f]{64})$", ln.strip())
    if m:
        withheld[m.group(1)] = m.group(3)
n_copy = n_pub = n_wh = 0
probs = []
for ln in open(os.path.join(O, "SHA256SUMS"), encoding="utf-8"):
    if not ln.strip():
        continue
    h, r = ln.rstrip("\n").split("  ", 1)
    r = r[2:] if r.startswith("./") else r
    if r in pub:
        if pub[r] == h and os.path.exists(os.path.join(O, r)):
            n_pub += 1
        else:
            probs.append(r)
    elif r in withheld:
        if withheld[r] == h:
            n_wh += 1
        else:
            probs.append(r)
    elif os.path.exists(os.path.join(O, r)) and sha(os.path.join(O, r)) == h:
        n_copy += 1
    else:
        probs.append(r)
say(not probs, "claim manifest: %d byte copies, %d publication copies, %d withheld, %d unaccounted" % (n_copy, n_pub, n_wh, len(probs)))
for r in probs[:10]:
    print("     " + r)
say(sha(os.path.join(O, "SHA256SUMS")) == sha(os.path.join(O, "SHA256SUMS.txt")), "object/SHA256SUMS is a byte copy of object/SHA256SUMS.txt")


# 3. own enumerator
def parse(path):
    k = n = None
    L = {}
    for ln in open(path, encoding="utf-8"):
        ln = ln.split("#", 1)[0].strip()
        if not ln:
            continue
        if k is None:
            k, n = map(int, ln.split())
            continue
        left, right = ln.split(":")
        t, i = map(int, left.split())
        L[(t, i)] = [int(x) for x in right.split()]
    for t in range(k):
        for i in range(n):
            L.setdefault((t, i), [])
    return k, n, L


def families(k, n, L):
    out = []

    def ext(fam):
        t = len(fam)
        if t == k:
            if fam[0] in L[(k - 1, fam[-1])]:
                out.append(tuple(fam))
            return
        for x in L[(t - 1, fam[-1])]:
            ext(fam + [x])
    for a in range(n):
        ext([a])
    return out


def matchings(k, fams):
    res = []

    def rec(start, chosen, used):
        res.append(tuple(chosen))
        for j in range(start, len(fams)):
            f = fams[j]
            if all(f[t] not in used[t] for t in range(k)):
                for t in range(k):
                    used[t].add(f[t])
                rec(j + 1, chosen + [f], used)
                for t in range(k):
                    used[t].discard(f[t])
    rec(0, [], [set() for _ in range(k)])
    return res


def blocks(k, L, F, M):
    part = {}
    for f in M:
        for t in range(k):
            part[(t, f[t])] = f[(t + 1) % k]
    for t in range(k):
        a = (t, F[t])
        x = F[(t + 1) % k]
        lst = L[a]
        if x not in lst:
            return False
        p = part.get(a)
        if p is not None and lst.index(x) >= lst.index(p):
            return False
    return True


def census(path):
    k, n, L = parse(path)
    fams = families(k, n, L)
    ms = matchings(k, fams)
    stable = [M for M in ms if not any(blocks(k, L, F, M) for F in fams)]
    return k, n, L, fams, ms, stable


base = {}
for name, exp in (("k4dsmi_n4.ksm", (8, 22, 0)), ("k4dsmi_n4_padfilled.ksm", (8, 22, 0)), ("control_drop_m0_w1.ksm", (7, 18, 2))):
    k, n, L, fams, ms, st = census(os.path.join(O, "objects", name))
    got = (len(fams), len(ms), len(st))
    say(got == exp, "part (a) %s: k=%d n=%d families=%d matchings=%d weakly_stable=%d (expected %d, %d, %d)" % ((name, k, n) + got + exp))
    if name == "k4dsmi_n4.ksm":
        base = dict(k=k, n=n, L=L, fams=fams, ms=ms)

# certificate table
LET = "ABCDEFGH"


def pfam(s):
    toks = s.strip("() ").split()
    return tuple(int(tok[1:]) for tok in toks)


rows = []
ok_rows = True
for ln in open(os.path.join(O, "objects", "cert_table_k4n4.txt"), encoding="utf-8"):
    m = re.match(r"^M\d+:\s*(.*?)\s+blocked by\s+(\(.*\))\s*$", ln.strip())
    if not m:
        continue
    left = m.group(1)
    M = tuple(sorted(pfam(x) for x in re.findall(r"\([^)]*\)", left))) if left != "empty" else tuple()
    F = pfam(m.group(2))
    rows.append(M)
    if F not in base["fams"] or not blocks(base["k"], base["L"], F, M) or any(f not in base["fams"] for f in M):
        ok_rows = False
allm = set(tuple(sorted(M)) for M in base["ms"])
say(ok_rows and len(rows) == 22 and len(set(rows)) == 22 and set(rows) == allm,
    "part (a) cert_table_k4n4.txt: %d rows, %d distinct, every named family blocks its matching: %s, rows = all matchings: %s"
    % (len(rows), len(set(rows)), ok_rows, set(rows) == allm))


# 4. lifts: subdivision of the type-1 arcs (PROOFS.md P2), entries in agent order then list order
def subdivide(k, n, L, T, m):
    entries = [(i, x) for i in range(n) for x in L[(T, i)]]
    assert len(entries) <= n
    K = k + m
    NL = {}
    for t in range(k):
        nt = t if t <= T else t + m
        for i in range(n):
            if t == T:
                NL[(nt, i)] = [e for e, (a, x) in enumerate(entries) if a == i]
            else:
                NL[(nt, i)] = list(L[(t, i)])
    for j in range(1, m + 1):
        for e in range(n):
            if e < len(entries):
                NL[(T + j, e)] = [e] if j < m else [entries[e][1]]
            else:
                NL[(T + j, e)] = []
    return K, n, NL


for m in range(1, 5):
    K, n2, NL = subdivide(base["k"], base["n"], base["L"], 1, m)
    path = os.path.join(O, "objects", "lift_k%d_n4.ksm" % (4 + m))
    k2, nn, L2 = parse(path)
    same = (k2, nn) == (K, n2) and L2 == NL
    _, _, _, fams, ms, st = census(path)
    say(same and (len(fams), len(ms), len(st)) == (8, 22, 0),
        "part (b) lift_k%d_n4.ksm: equals the subdivision built here: %s; families=%d matchings=%d weakly_stable=%d"
        % (4 + m, same, len(fams), len(ms), len(st)))

# 5. part (c): 946 and the CNF object
tuples = list(itertools.product(range(3), repeat=4))
cnt = [0] * 4


def rec(start, used, r):
    cnt[r] += 1
    for j in range(start, len(tuples)):
        q = tuples[j]
        if all(q[t] not in used[t] for t in range(4)):
            for t in range(4):
                used[t].add(q[t])
            rec(j + 1, used, r + 1)
            for t in range(4):
                used[t].discard(q[t])


rec(0, [set() for _ in range(4)], 0)
say(cnt == [1, 81, 648, 216] and sum(cnt) == 946, "part (c) sets of disjoint 4-tuples at n = 3 by size: %s, total %d (expected 946)" % (cnt, sum(cnt)))
raw = gzip.open(os.path.join(O, "objects", "k4n3_sb.cnf.gz")).read()
hdr = raw.split(b"\n", 1)[0].decode()
for ln in raw.split(b"\n"):
    if ln.startswith(b"p "):
        hdr = ln.decode()
        break
say(sha_bytes(raw) == "412e127dbb7bbefae79cadfe6e0e30508b4e96eb80bd6835fc69c725892eb011" and hdr.split() == ["p", "cnf", "6882", "28270"],
    "part (c) k4n3_sb.cnf.gz unpacked: sha256 %s, header '%s'" % (sha_bytes(raw), hdr))
print("NOT CHECKED SAT solving and drat-trim (UNSAT of the CNF; proofs not shipped): object/REPRODUCE.md")
print("NOT CHECKED soundness arguments P3-P6 and the subdivision lemma for k > 8: object/PROOFS.md")
print("failures: %d" % len(FAIL))
print("PASS" if not FAIL else "FAIL")
sys.exit(1 if FAIL else 0)
