#!/usr/bin/env python3
"""rechk.py -- lens census3-cert, run 2026-12-01-2140. Python standard library only (no pysat, no numpy).
Re-checks the size-3 core census artefacts of this lens.

  rechk.py reps DIR            the 3 class representatives DIR/K3_0{0,1,2}.cyc3: parse, reduced, 16 entries, no weakly
                               stable matching (brute force over ALL sets of disjoint acceptable families), orbit size
                               under G (|G| = 648), pairwise non-isomorphic, canonical codes; every single-entry deletion
                               of a representative has a stable matching (positive controls).
  rechk.py randtest N SEED BIN random instances (and all 1944 images of the representatives): the C census stability test
                               (BIN solvefile) against this file's brute force; prints mismatches.
  rechk.py certs SATDIR        every k = 0..27 has a summary record with final UNSAT and drat-trim "s VERIFIED"; classes
                               only at k = 16, exactly the 3 canonical codes; sha256 of every kept CNF (.cnf.gz,
                               uncompressed bytes) equals the recorded one; drat-trim re-run on every kept proof.
Definitions: agent v = 3g + i (g = 0 men, 1 women, 2 dogs); lists[v] = tuple of indices of gender g+1, best first.
"""
import glob, gzip, hashlib, itertools, json, os, random, subprocess, sys, tempfile

CANON = {"K3_00": 0x000118e04bb41389, "K3_01": 0x000118e04bd81389, "K3_02": 0x000118e04be41389}


def parse(path):
    rows = []
    for ln in open(path):
        ln = ln.split("#", 1)[0].strip()
        if ln:
            rows.append(tuple(int(x) for x in ln.split()))
    assert rows[0] == (3,) and len(rows) == 10, path
    return tuple(rows[1:])


def acceptable(lists):
    return [(m, w, d) for m in range(3) for w in range(3) for d in range(3)
            if w in lists[m] and d in lists[3 + w] and m in lists[6 + d]]


def blocks(lists, t, partner):
    m, w, d = t
    for v, y in ((m, w), (3 + w, d), (6 + d, m)):
        if v in partner and not lists[v].index(y) < lists[v].index(partner[v]):
            return False
    return True


def has_stable(lists):
    fams = acceptable(lists)
    for r in range(0, 4):
        for M in itertools.combinations(fams, r):
            agents = [a for (m, w, d) in M for a in (m, 3 + w, 6 + d)]
            if len(set(agents)) != len(agents):
                continue
            partner = {}
            for (m, w, d) in M:
                partner[m] = w; partner[3 + w] = d; partner[6 + d] = m
            if not any(blocks(lists, t, partner) for t in fams if t not in M):
                return True
    return False


def is_reduced(lists):
    fams = acceptable(lists)
    for v in range(9):
        g, i = divmod(v, 3)
        for j in lists[v]:
            key = [(m, w, d) for (m, w, d) in fams if (g == 0 and (m, w) == (i, j)) or (g == 1 and (w, d) == (i, j))
                   or (g == 2 and (d, m) == (i, j))]
            if not key:
                return False
    return True


def images(lists):
    out = set()
    for r in range(3):
        for p in itertools.product(list(itertools.permutations(range(3))), repeat=3):
            new = [None] * 9
            for g in range(3):
                for i in range(3):
                    new[3 * ((g + r) % 3) + p[g][i]] = tuple(p[(g + 1) % 3][j] for j in lists[3 * g + i])
            out.add(tuple(new))
    return out


def code(lists):
    c = 0
    for v in range(9):
        for x, j in enumerate(lists[v]):
            c |= (j + 1) << (6 * v + 2 * x)
    return c


def reps(d):
    orbits = {}
    for name in sorted(CANON):
        L = parse(os.path.join(d, name + ".cyc3"))
        imgs = images(L)
        cmin = min(code(x) for x in imgs)
        ent = sum(len(x) for x in L)
        st = has_stable(L)
        red = is_reduced(L)
        used = sum(1 for v in range(9) if L[v])
        dels = 0; dels_stable = 0
        for v in range(9):
            for x in range(len(L[v])):
                L2 = list(L); L2[v] = L[v][:x] + L[v][x + 1:]
                dels += 1; dels_stable += has_stable(tuple(L2))
        print("%s entries %d reduced %s stable_matching %s orbit %d canon %016x expected %s nonempty_lists %d "
              "single_deletions %d with_stable %d" % (name, ent, red, st, len(imgs), cmin,
                                                      "OK" if cmin == CANON[name] else "MISMATCH", used, dels, dels_stable))
        orbits[name] = imgs
    names = sorted(orbits)
    for a, b in itertools.combinations(names, 2):
        print("orbits %s %s disjoint %s" % (a, b, not (orbits[a] & orbits[b])))


def randtest(n, seed, binpath):
    rng = random.Random(seed)
    inst = []
    for _ in range(n):
        p = rng.choice([0.4, 0.55, 0.7, 0.85, 1.0])
        L = []
        for v in range(9):
            s = [j for j in range(3) if rng.random() < p]
            rng.shuffle(s)
            L.append(tuple(s))
        inst.append(tuple(L))
    here = os.path.dirname(os.path.abspath(__file__))
    for name in CANON:
        inst += sorted(images(parse(os.path.join(here, "..", "result", name + ".cyc3"))))
    base_imgs = inst[n:]
    for L in base_imgs:  # mutants: insert one absent entry at a random position, or delete one entry
        for _ in range(3):
            v = rng.randrange(9); L2 = list(L)
            absent = [j for j in range(3) if j not in L[v]]
            if absent and rng.random() < 0.7:
                lv = list(L[v]); lv.insert(rng.randrange(len(lv) + 1), rng.choice(absent)); L2[v] = tuple(lv)
            elif L[v]:
                x = rng.randrange(len(L[v])); L2[v] = L[v][:x] + L[v][x + 1:]
            inst.append(tuple(L2))
    txt = "".join("|".join(",".join(map(str, l)) for l in L) + "\n" for L in inst)
    out = subprocess.run([binpath, "solvefile"], input=txt, capture_output=True, text=True).stdout.split()
    assert len(out) == len(inst)
    mism = 0; nsolv = 0; nuns = 0
    for L, o in zip(inst, out):
        b = has_stable(L)
        nsolv += b; nuns += (not b)
        if b != (o == "1"):
            mism += 1
            print("MISMATCH", L, "brute", b, "C", o)
    print("randtest instances %d (random %d + rep images and their one-entry mutants %d) brute_solvable %d brute_unsolvable %d mismatches %d" % (
        len(inst), n, len(inst) - n, nsolv, nuns, mism))


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def certs(satdir):
    here = os.path.dirname(os.path.abspath(__file__))
    drat = os.path.abspath(os.path.join(here, "..", "..", "..", "tools", "drat-trim"))
    recs = {}
    for f in glob.glob(os.path.join(satdir, "summary_k*.json")):
        for r in json.load(open(f)):
            recs[r["k"]] = r
    ok = True
    allcls = set()
    for k in range(28):
        r = recs.get(k)
        if r is None:
            print("k=%d MISSING" % k); ok = False; continue
        good = r["final_solve"] == "UNSAT" and r["drat_trim"] == "s VERIFIED"
        cls = [int(c["canon"], 16) for c in r["class_list"]]
        allcls |= set((k, c) for c in cls)
        cnfgz = os.path.join(satdir, "k%02d.cnf.gz" % k)
        cnf_ok = None
        blk_note = "no CNF"
        if os.path.exists(cnfgz):
            data = gzip.open(cnfgz).read()
            cnf_ok = sha_bytes(data) == r["cnf_sha256"]
            # blocking clauses (54 literals over the primary variables 1..54): each must exclude exactly one labelled
            # image of a known class (otherwise the final UNSAT would not exclude other classes)
            nblk = 0; bad = 0; seen = set()
            pairs = [(0, 1), (0, 2), (1, 2)]
            for ln in data.decode().splitlines():
                if ln.startswith("p") or ln.startswith("c"):
                    continue
                lits = [int(x) for x in ln.split()][:-1]
                if len(lits) != 54 or any(abs(l) > 54 for l in lits) or len(set(abs(l) for l in lits)) != 54:
                    continue
                nblk += 1
                asg = set(-l for l in lits)
                lists = []
                for v in range(9):
                    g, i = divmod(v, 3)
                    pres = [j for j in range(3) if (1 + 9 * g + 3 * i + j) in asg]
                    def above(a, b, v=v):
                        return (28 + 3 * v + pairs.index((a, b))) in asg if a < b else (28 + 3 * v + pairs.index((b, a))) not in asg
                    lists.append(tuple(sorted(pres, key=lambda a: sum(1 for b in pres if b != a and above(b, a)))))
                lists = tuple(lists)
                if sum(len(x) for x in lists) != k or min(code(x) for x in images(lists)) not in CANON.values():
                    bad += 1
                seen.add(lists)
            if nblk != r["labelled_blocked"] or bad or len(seen) != nblk:
                ok = False
            blk_note = "blocking_clauses %d distinct %d non_class_images %d" % (nblk, len(seen), bad)
        prf_gz = os.path.join(satdir, "k%02d.drat.gz" % k)
        rerun = "proof not kept (sha256 %s, %s bytes)" % ((r["proof_sha256"] or "")[:16], r["proof_bytes"])
        if os.path.exists(prf_gz) and os.path.exists(cnfgz):
            with tempfile.TemporaryDirectory() as td:
                c1 = os.path.join(td, "f.cnf"); p1 = os.path.join(td, "f.drat")
                open(c1, "wb").write(gzip.open(cnfgz).read())
                pb = gzip.open(prf_gz).read(); open(p1, "wb").write(pb)
                if sha_bytes(pb) != r["proof_sha256"]:
                    rerun = "PROOF SHA MISMATCH"
                else:
                    o = subprocess.run([drat, c1, p1], capture_output=True, text=True, timeout=1800).stdout
                    v = [x for x in o.splitlines() if x.startswith("s ")]
                    rerun = "drat-trim rerun: " + (v[-1] if v else "no verdict")
        ok &= good and cnf_ok is not False
        print("k=%d models %d classes %d blocked %d final %s recorded_drat '%s' cnf_sha_ok %s %s; %s" % (
            k, r["models_enumerated"], len(cls), r["labelled_blocked"], r["final_solve"], r["drat_trim"], cnf_ok, rerun,
            blk_note))
    expect = set((16, c) for c in CANON.values())
    print("classes found (k, canon):", sorted((k, "%016x" % c) for k, c in allcls))
    print("census statement holds per records:", ok and allcls == expect)


if __name__ == "__main__":
    if sys.argv[1] == "reps":
        reps(sys.argv[2])
    elif sys.argv[1] == "randtest":
        randtest(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "certs":
        certs(sys.argv[2])
