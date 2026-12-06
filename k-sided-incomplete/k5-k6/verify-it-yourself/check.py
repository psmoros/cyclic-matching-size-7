#!/usr/bin/env python3
"""Package checker for lead result KDSMI56 (V3R1T4S charter quarry Q35 lead; hunting run 2026-12-02-1638, claim folder
2026-12-02-1817). Python 3.8+ standard library only, offline. Run from the package folder:
    python3 verify-it-yourself/check.py

Default tier (stdlib, seconds; each line prints OK or FAIL, anything not checked prints NOT CHECKED):
 1. sha256 of every object/ file against verify-it-yourself/object_sha256.txt (nothing missing, nothing extra);
 2. every line of the claim manifest object/SHA256SUMS is accounted for: a byte copy in object/, a disclosed
    publication copy (object/PUBLICATION_COPIES.txt, original sha256), a withheld file (object/WITHHELD.md) or a large
    file kept in the claim folder (object/LARGE_FILES.md, with the same sha256 as the manifest);
 3. the claimed sums: objects/CNF_SHA256.txt states the four certified CNFs' sha256 and headers exactly as CLAIM.md,
    and the lifts have the claimed sha256;
 4. part (b): own enumeration (from the model in object/CLAIM.md) of all acceptable families and matchings of
    lift_k5_n4.ksm and lift_k6_n4.ksm: 8 families, 22 matchings, 0 weakly stable;
 5. the k = 6 case-C2 cube cover, re-checked from the saved logs with this file's own code: the 64 cubes of
    objects/k6n3_c2_cubes.txt are exactly the sign patterns of variables 9 18 27 36 45 54; each has
    "result=UNSAT drat=VERIFIED" in the summary and a drat-trim log that reports 1574682 input clauses, has no WARNING,
    no "formula contains empty clause", no "trivial UNSAT", has "finished parsing", "detected empty clause",
    "verification time" and exactly one "s " line, "s VERIFIED"; the same strict rule for the three single-CNF logs.
Optional tiers (environment variables):
 - V3R1T4S_KDSMI56_CLAIM=PATH (the claim folder): the large files (the CNFs) are checked there: sha256 of each .gz as
   in the manifest, and sha256 and header of each uncompressed CNF as claimed (about 10 s).
 - V3R1T4S_KDSMI56_DRAT=1 with DRAT_TRIM=PATH (a drat-trim binary) and SAT_PY=PATH (a Python with python-sat) and the
   claim tier above: solve the k = 5 case-3k CNF with cadical195 and stream the proof into drat-trim
   (object/author_code/stream_cube2.py), then apply the strict log rule (about 10 s). V3R1T4S_KDSMI56_FULL=1 adds the
   k = 5 case-C2 and k = 6 case-3k CNFs (about 2 min). The 64 cube runs (about 25 min) are left to object/REPRODUCE.md.
NOT CHECKED by any tier: the written arguments (object/PROOFS.md) and the soundness of every clause family.
"""
import gzip, hashlib, itertools, os, re, subprocess, sys, tempfile

FAIL = []
O = "object"
V = "verify-it-yourself"
CNFS = {  # object path -> (sha256 of the uncompressed CNF, header)
    "objects/k5n3_3k.cnf.gz": ("7a27c1c78fd4a4f080955393b1830a0b7a4ebe0c1c6708d34a86ed2cc6c0b056", "p cnf 59229 301078"),
    "objects/k5n3_c2.cnf.gz": ("a4250e93bef14620b21596d888623677423682db65d835062630db9d2cad542d", "p cnf 59229 301064"),
    "objects/k6n3_3k.cnf.gz": ("5ea20b70833500d9204837d6662dccac77ddaec2690e7dc7119786a7117188f1", "p cnf 154698 929263"),
    "objects/k6n3_c2.cnf.gz": ("d37b29cb9c9844f016d23ff9ddf927f6747d9c4b12023aa9681f6d3135bcde4f", "p cnf 261846 1574676"),
}
LIFTS = {"objects/lift_k5_n4.ksm": "7405956f80971cf38c49f8e2210f7dfb72d088b5dbd21149a597b0648f7c2028",
         "objects/lift_k6_n4.ksm": "e084d290078b94d4aaecc583b114669c6704f087dd911062ec32e3738f0d2d57"}
SINGLE_LOGS = {"outputs/k5n3/drat_k5n3_3k_cadical195.txt": 301078,
               "outputs/k5n3/drat_k5n3_c2_cadical195.txt": 301064,
               "outputs/k6n3_3k/drat_k6n3_3k_cadical195.txt": 929263}


def say(ok, msg):
    print(("OK   " if ok else "FAIL ") + msg)
    if not ok:
        FAIL.append(msg)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha(p):
    with open(p, "rb") as fh:
        return sha_bytes(fh.read())


def strict(text, clauses):
    sl = [x.strip() for x in text.splitlines() if x.startswith("s ")]
    return (sl == ["s VERIFIED"] and ("and %d clauses" % clauses) in text and "WARNING" not in text
            and "formula contains empty clause" not in text and "trivial UNSAT" not in text
            and "finished parsing" in text and "detected empty clause" in text and "verification time" in text)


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
def table(name, rx):
    d = {}
    p = os.path.join(O, name)
    if os.path.exists(p):
        for ln in open(p, encoding="utf-8"):
            m = re.match(rx, ln.strip())
            if m:
                d[m.group(1)] = m.group(2)
    return d

pub = {}
if os.path.exists(os.path.join(O, "PUBLICATION_COPIES.txt")):
    for ln in open(os.path.join(O, "PUBLICATION_COPIES.txt"), encoding="utf-8"):
        m = re.match(r"^([0-9a-f]{64})  (\S+)$", ln.strip())
        if m:
            pub[m.group(2)] = m.group(1)
withheld = table("WITHHELD.md", r"^- (\S+)  \d+  ([0-9a-f]{64})$")
large = table("LARGE_FILES.md", r"^- (\S+)  \d+  ([0-9a-f]{64})$")
manifest = {}
n_copy = n_pub = n_wh = n_large = 0
probs = []
for ln in open(os.path.join(O, "SHA256SUMS"), encoding="utf-8"):
    if not ln.strip():
        continue
    h, r = ln.rstrip("\n").split("  ", 1)
    r = r[2:] if r.startswith("./") else r
    manifest[r] = h
    if r in pub:
        ok = pub[r] == h and os.path.exists(os.path.join(O, r))
        n_pub += ok
    elif r in withheld:
        ok = withheld[r] == h
        n_wh += ok
    elif r in large:
        ok = large[r] == h and not os.path.exists(os.path.join(O, r))
        n_large += ok
    else:
        ok = os.path.exists(os.path.join(O, r)) and sha(os.path.join(O, r)) == h
        n_copy += ok
    if not ok:
        probs.append(r)
say(not probs and n_copy > 0, "claim manifest: %d byte copies, %d publication copies, %d withheld, %d large (kept in the claim folder), %d unaccounted"
    % (n_copy, n_pub, n_wh, n_large, len(probs)))
for r in probs[:10]:
    print("     " + r)
say(sha(os.path.join(O, "SHA256SUMS")) == sha(os.path.join(O, "SHA256SUMS.txt")), "object/SHA256SUMS is a byte copy of object/SHA256SUMS.txt")
say(set(withheld) <= {"author_code/kcegar_tops.py", "author_code/kcegar_multi.py"} and len(withheld) == 2,
    "withheld files are exactly the two named in author_code/WITHHOLD_IN_PACKAGE.txt: %s" % sorted(withheld))

# 3. claimed sums
txt = open(os.path.join(O, "objects", "CNF_SHA256.txt"), encoding="utf-8").read()
stated = {}
for ln in txt.splitlines():
    m = re.match(r"^([0-9a-f]{64})  (\S+)  (p cnf \d+ \d+)$", ln.strip())
    if m:
        stated["objects/" + m.group(2)] = (m.group(1), m.group(3))
say(all(stated.get(r) == v for r, v in CNFS.items()), "objects/CNF_SHA256.txt states the four certified CNFs as claimed (sha256 and header)")
claim_txt = open(os.path.join(O, "CLAIM.md"), encoding="utf-8").read()
say(all(v[0] in claim_txt and v[1] in claim_txt for v in CNFS.values()) and all(h in claim_txt for h in LIFTS.values()),
    "CLAIM.md names the same four CNF sha256 values, headers and lift sha256 values")
for r, h in LIFTS.items():
    say(os.path.exists(os.path.join(O, r)) and sha(os.path.join(O, r)) == h, "%s sha256 %s" % (r, h[:16] + "..."))


# 4. own enumerator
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


for r in sorted(LIFTS):
    k, n, L = parse(os.path.join(O, r))
    fams = families(k, n, L)
    ms = matchings(k, fams)
    st = [M for M in ms if not any(blocks(k, L, F, M) for F in fams)]
    say((n, len(fams), len(ms), len(st)) == (4, 8, 22, 0),
        "part (b) %s: k=%d n=%d families=%d matchings=%d weakly_stable=%d (expected n=4, 8, 22, 0)" % (r, k, n, len(fams), len(ms), len(st)))

# 5. cube cover and single logs
VARS = [9, 18, 27, 36, 45, 54]
patterns = [tuple(s * v for s, v in zip(signs, VARS)) for signs in itertools.product([1, -1], repeat=6)]
cubes = []
for ln in open(os.path.join(O, "objects", "k6n3_c2_cubes.txt"), encoding="utf-8"):
    if ln.strip() and not ln.startswith("#"):
        cubes.append(tuple(int(x) for x in ln.split()))
say(cubes == patterns, "objects/k6n3_c2_cubes.txt: %d cubes, equal to the 64 sign patterns of %s in run order" % (len(cubes), VARS))
summ = {}
for ln in open(os.path.join(O, "outputs", "k6n3_c2", "cubes_k6c2_summary.txt"), encoding="utf-8"):
    m = re.search(r"cube=(\S+)", ln)
    if m:
        summ[m.group(1)] = summ.get(m.group(1), False) or (" result=UNSAT " in ln and " drat=VERIFIED " in ln)
LD = os.path.join(O, "outputs", "k6n3_c2", "cube_logs")
nok = 0
badc = []
for c in patterns:
    key = ",".join(map(str, c))
    name = "drat_%s.txt" % key.replace(",", "_").replace("-", "n")
    p = os.path.join(LD, name)
    if summ.get(key) and os.path.exists(p) and strict(open(p, encoding="utf-8", errors="replace").read(), 1574682):
        nok += 1
    else:
        badc.append(name)
say(nok == 64 and len(os.listdir(LD)) == 64, "k = 6 case C2 cube cover: %d of 64 cubes UNSAT in the summary with a strict 's VERIFIED' drat-trim log (1574682 clauses)" % nok)
for nm in badc[:5]:
    print("     " + nm)
for r, ncl in sorted(SINGLE_LOGS.items()):
    say(strict(open(os.path.join(O, r), encoding="utf-8", errors="replace").read(), ncl), "strict drat-trim log %s (%d clauses)" % (r, ncl))

# optional tiers
CL = os.environ.get("V3R1T4S_KDSMI56_CLAIM")
if CL and os.path.isdir(CL):
    for r, (h, hdr) in sorted(CNFS.items()):
        p = os.path.join(CL, r)
        raw = gzip.open(p).read() if os.path.exists(p) else b""
        first = next((x.decode() for x in raw.split(b"\n", 50)[:50] if x.startswith(b"p ")), "")
        gz_ok = os.path.exists(p) and sha(p) == manifest.get(r)
        say(gz_ok and sha_bytes(raw) == h and first == hdr, "claim tier %s: .gz sha256 as in the manifest: %s; uncompressed sha256 %s; header '%s'" % (r, gz_ok, sha_bytes(raw)[:16] + "...", first))
        del raw
    if os.environ.get("V3R1T4S_KDSMI56_DRAT") == "1" and os.environ.get("DRAT_TRIM") and os.environ.get("SAT_PY"):
        todo = ["objects/k5n3_3k.cnf.gz"]
        if os.environ.get("V3R1T4S_KDSMI56_FULL") == "1":
            todo += ["objects/k5n3_c2.cnf.gz", "objects/k6n3_3k.cnf.gz"]
        for r in todo:
            sd = tempfile.mkdtemp(prefix="kdsmi56_")
            log = os.path.join(sd, "drat.txt")
            pr = subprocess.run([os.environ["SAT_PY"], os.path.join(O, "author_code", "stream_cube2.py"), os.path.join(CL, r),
                                 os.environ["DRAT_TRIM"], log, "cadical195", "900", "none", sd], capture_output=True, text=True)
            v = [x for x in pr.stdout.splitlines() if x.startswith("CUBE_VERDICT")]
            t = open(log, encoding="utf-8", errors="replace").read() if os.path.exists(log) else ""
            ncl = int(CNFS[r][1].split()[-1])
            say(bool(v) and " result=UNSAT drat=VERIFIED " in v[0] + " " and strict(t, ncl), "drat tier %s: %s; strict log: %s" % (r, v[0] if v else "no verdict", strict(t, ncl)))
            for f in os.listdir(sd):
                os.remove(os.path.join(sd, f))
            os.rmdir(sd)
    else:
        print("NOT CHECKED drat-trim re-verification (set V3R1T4S_KDSMI56_DRAT=1, DRAT_TRIM and SAT_PY; see object/REPRODUCE.md)")
else:
    print("NOT CHECKED the certified CNFs themselves (files over 1 MB, object/LARGE_FILES.md; set V3R1T4S_KDSMI56_CLAIM to the claim folder)")
    print("NOT CHECKED drat-trim re-verification of the CNFs (needs the CNFs, a SAT solver and drat-trim: object/REPRODUCE.md)")
print("NOT CHECKED the written arguments and the soundness of every clause family (object/PROOFS.md)")
print("failures: %d" % len(FAIL))
print("PASS" if not FAIL else "FAIL")
sys.exit(1 if FAIL else 0)
