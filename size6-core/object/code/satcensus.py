#!/usr/bin/env python3
"""satcensus.py -- lens census3-cert, run 2026-12-01-2140 (written from scratch for this lens).
SAT enumeration of reduced size-3 3DSMI instances with no weakly stable matching, one CNF per entry count k = 0..27,
with blocking clauses for EVERY image (under G = relabelling within genders x gender rotation, |G| = 648) of every
class found; the final UNSAT CNF of each k is re-solved from scratch with proof logging (Glucose 4, DRUP) and checked
by drat-trim.

Variables (primary, 54): e(g,i,j) "agent (g,i) lists agent (g+1,j)" (27); q(v,a,b), a<b, "agent v ranks a above b" (27).
Canonical order variables: absent entries sit below all present ones, absent ones among themselves in index order;
so every instance has exactly ONE assignment of the 54 primary variables (transitivity clauses make q a linear order).
Auxiliary: A(t) <-> all three edges of family t; B(t,M) -> family t blocks partial matching M; cardinality counter.
Clauses: transitivity; canonical order of absent entries; A(t) definitions; reducedness (e -> OR of A(t) over the 3
families through e); for every one of the 172 partial matchings M of the complete size-3 instance:
   OR_{t in M} -A(t)  v  OR_{t not in M} B(t,M)
with B(t,M) -> A(t) and B(t,M) -> "member strictly prefers its t-partner to its M-partner" for each matched member
(t is skipped if a member has the same partner in t and M); exactly k primary edge variables true.
Completeness of the encoding (the direction the census needs): for every reduced instance with k entries and no weakly
stable matching, its canonical primary assignment, A by definition, B(t,M) = "t blocks M" and the counter values satisfy
every clause. No symmetry-breaking clause is used (so nothing about symmetry can be unsound); symmetry enters only
through the blocking clauses, each of which removes exactly one labelled instance that is an image of a found class.
Each model is re-checked by a separate brute force (all partial matchings) before it is accepted.
usage: satcensus.py OUTDIR [KMIN KMAX]
"""
import gzip, hashlib, itertools, json, os, subprocess, sys, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DRAT = os.path.join(RUN, "tools", "drat-trim")

PAIRS = [(0, 1), (0, 2), (1, 2)]


def ev(g, i, j):
    return 1 + 9 * g + 3 * i + j


def qv(v, a, b):
    return 28 + 3 * v + PAIRS.index((a, b))


def pref(v, y, x):
    """literal: agent v strictly prefers y to x (indices in next gender)"""
    return qv(v, y, x) if y < x else -qv(v, x, y)


def fam_edges(t):
    m, w, d = t
    return [ev(0, m, w), ev(1, w, d), ev(2, d, m)]


FAMS = [(m, w, d) for m in range(3) for w in range(3) for d in range(3)]
AV = {t: 55 + k for k, t in enumerate(FAMS)}


def all_partial_matchings():
    out = []
    def rec(start, used, cur):
        out.append(tuple(cur))
        for k in range(start, 27):
            m, w, d = FAMS[k]
            if (m, 0) in used or (w, 1) in used or (d, 2) in used:
                continue
            rec(k + 1, used | {(m, 0), (w, 1), (d, 2)}, cur + [FAMS[k]])
    rec(0, frozenset(), [])
    return out


def base_cnf(k):
    cls = []
    for v in range(9):
        q01, q02, q12 = qv(v, 0, 1), qv(v, 0, 2), qv(v, 1, 2)
        cls += [[-q01, -q12, q02], [q01, q12, -q02]]
        g, i = divmod(v, 3)
        for (a, b) in PAIRS:
            ea, eb, q = ev(g, i, a), ev(g, i, b), qv(v, a, b)
            cls += [[-ea, eb, q], [ea, -eb, -q], [ea, eb, q]]
    for t in FAMS:
        es = fam_edges(t)
        cls += [[-AV[t], x] for x in es] + [[AV[t]] + [-x for x in es]]
    for g in range(3):
        for i in range(3):
            for j in range(3):
                if g == 0:
                    through = [(i, j, d) for d in range(3)]
                elif g == 1:
                    through = [(m, i, j) for m in range(3)]
                else:
                    through = [(j, w, i) for w in range(3)]
                cls.append([-ev(g, i, j)] + [AV[t] for t in through])
    top = 81
    mats = all_partial_matchings()
    for M in mats:
        partner = {}
        for (m, w, d) in M:
            partner[(0, m)] = w; partner[(1, w)] = d; partner[(2, d)] = m
        clause = [-AV[t] for t in M]
        for t in FAMS:
            if t in M:
                continue
            m, w, d = t
            conds, skip = [], False
            for (g, idx, y) in ((0, m, w), (1, w, d), (2, d, m)):
                if (g, idx) in partner:
                    x = partner[(g, idx)]
                    if x == y:
                        skip = True
                        break
                    conds.append(pref(3 * g + idx, y, x))
            if skip:
                continue
            top += 1
            b = top
            clause.append(b)
            cls.append([-b, AV[t]])
            cls += [[-b, c] for c in conds]
        cls.append(clause)
    card = CardEnc.equals(lits=[ev(g, i, j) for g in range(3) for i in range(3) for j in range(3)], bound=k,
                          top_id=top, encoding=EncType.seqcounter)
    cls += card.clauses
    top = max([top] + [abs(l) for c in card.clauses for l in c])
    return cls, top, len(mats)


def decode(model):
    s = set(l for l in model if l > 0)
    lists = []
    for v in range(9):
        g, i = divmod(v, 3)
        present = [j for j in range(3) if ev(g, i, j) in s]
        def above(a, b):
            return (qv(v, a, b) in s) if a < b else (qv(v, b, a) not in s)
        snapshot = list(present)  # list.sort empties the list while sorting, so the key must not read it
        order = sorted(snapshot, key=lambda a: sum(1 for b in snapshot if b != a and above(b, a)))
        lists.append(tuple(order))
    return tuple(lists)


def primary_assignment(lists):
    lits = []
    for v in range(9):
        g, i = divmod(v, 3)
        L = lists[v]
        for j in range(3):
            lits.append(ev(g, i, j) if j in L else -ev(g, i, j))
        pos = {j: (L.index(j) if j in L else 3 + j) for j in range(3)}
        for (a, b) in PAIRS:
            lits.append(qv(v, a, b) if pos[a] < pos[b] else -qv(v, a, b))
    return lits


GROUP = [(r, p) for r in range(3) for p in itertools.product(list(itertools.permutations(range(3))), repeat=3)]


def image(lists, r, p):
    out = [None] * 9
    for v in range(9):
        g, i = divmod(v, 3)
        out[3 * ((g + r) % 3) + p[g][i]] = tuple(p[(g + 1) % 3][j] for j in lists[v])
    return tuple(out)


def code(lists):
    c = 0
    for v in range(9):
        lc = 0
        for x, j in enumerate(lists[v]):
            lc |= (j + 1) << (2 * x)
        c |= lc << (6 * v)
    return c


def brute_stable_exists(lists):
    """separate check: enumerate every set of disjoint acceptable families; blocking scan."""
    acc = [(m, w, d) for m in range(3) for w in range(3) for d in range(3)
           if w in lists[m] and d in lists[3 + w] and m in lists[6 + d]]
    def rank(v, x):
        return lists[v].index(x)
    def blocks(t, M):
        if t in M:
            return False
        pm = {}
        for (m, w, d) in M:
            pm[m] = w; pm[3 + w] = d; pm[6 + d] = m
        m, w, d = t
        for v, y in ((m, w), (3 + w, d), (6 + d, m)):
            if v in pm and not rank(v, y) < rank(v, pm[v]):
                return False
        return True
    def rec(start, used, M):
        if not any(blocks(t, M) for t in acc):
            return True
        for k in range(start, len(acc)):
            m, w, d = acc[k]
            if m in used or 3 + w in used or 6 + d in used:
                continue
            if rec(k + 1, used | {m, 3 + w, 6 + d}, M + [acc[k]]):
                return True
        return False
    return rec(0, frozenset(), [])


def reduced(lists):
    for v in range(9):
        g, i = divmod(v, 3)
        for j in lists[v]:
            ok = False
            for z in range(3):
                if g == 0:
                    m, w, d = i, j, z
                elif g == 1:
                    m, w, d = z, i, j
                else:
                    m, w, d = j, z, i
                if w in lists[m] and d in lists[3 + w] and m in lists[6 + d]:
                    ok = True
            if not ok:
                return False
    return True


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    outdir = sys.argv[1]
    kmin, kmax = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 27)
    os.makedirs(outdir, exist_ok=True)
    summary = []
    for k in range(kmin, kmax + 1):
        t0 = time.time()
        cls, top, nmat = base_cnf(k)
        s = Solver(name="cd195", bootstrap_with=cls)
        classes = {}
        blocks = set()
        nmodels = 0
        while s.solve():
            nmodels += 1
            model = s.get_model()
            lists = decode(model)
            assert set(primary_assignment(lists)) == set(l for l in model if abs(l) <= 54), lists
            assert reduced(lists), lists
            assert sum(len(L) for L in lists) == k
            if brute_stable_exists(lists):
                raise SystemExit("model with a stable matching (encoding bug): %r" % (lists,))
            imgs = set(image(lists, r, p) for (r, p) in GROUP)
            c = min(code(x) for x in imgs)
            classes[c] = {"canon": "%016x" % c, "orbit": len(imgs), "rep": [list(L) for L in min(imgs, key=code)]}
            for x in imgs:
                bc = tuple(sorted((-l for l in primary_assignment(x)), key=abs))
                if bc not in blocks:
                    blocks.add(bc)
                    s.add_clause(list(bc))
        s.delete()
        t_enum = time.time() - t0
        # final CNF, deterministic: base clauses then sorted blocking clauses
        final = cls + [list(b) for b in sorted(blocks)]
        cnf = os.path.join(outdir, "k%02d.cnf" % k)
        with open(cnf, "w") as f:
            f.write("p cnf %d %d\n" % (top, len(final)))
            for c in final:
                f.write(" ".join(map(str, c)) + " 0\n")
        g = Solver(name="g4", bootstrap_with=final, with_proof=True)
        res = g.solve()
        # proofs are written to PROOFDIR (default OUTDIR); a large proof is deleted after drat-trim, a small one gzipped into OUTDIR
        prf = os.path.join(os.environ.get("PROOFDIR", outdir), "k%02d.drat" % k)
        verdict = "n/a"
        if res is False:
            with open(prf, "w") as f:
                for ln in g.get_proof():
                    f.write(ln + "\n")
            p = subprocess.run([DRAT, cnf, prf], capture_output=True, text=True, timeout=1200)
            vl = [ln for ln in p.stdout.splitlines() if ln.startswith("s ")]
            verdict = vl[-1] if vl else "no verdict (exit %d)" % p.returncode
            with open(os.path.join(outdir, "k%02d.drat_trim.txt" % k), "w") as f:
                f.write(p.stdout[-3000:])
        g.delete()
        proof_bytes = os.path.getsize(prf) if res is False else None
        proof_sha = sha(prf) if res is False else None
        cnf_sha = sha(cnf)
        kept = []
        if res is False:
            if proof_bytes > 5_000_000:
                os.remove(prf)  # large: verified above, sha256 recorded, regenerable (deterministic CNF, Glucose 4)
            else:
                subprocess.run(["gzip", "-n", "-f", prf])
                if os.path.dirname(os.path.abspath(prf)) != os.path.abspath(outdir):
                    os.replace(prf + ".gz", os.path.join(outdir, os.path.basename(prf) + ".gz"))
                kept.append(os.path.basename(prf) + ".gz")
        subprocess.run(["gzip", "-n", "-f", cnf]); kept.append(os.path.basename(cnf) + ".gz")
        rec = {"k": k, "matchings": nmat, "vars": top, "base_clauses": len(cls), "models_enumerated": nmodels,
               "classes": len(classes), "labelled_blocked": len(blocks), "final_solve": "UNSAT" if res is False else "SAT",
               "drat_trim": verdict, "cnf_sha256": cnf_sha, "proof_sha256": proof_sha,
               "proof_bytes": proof_bytes, "files_kept": kept,
               "enum_seconds": round(t_enum, 2), "total_seconds": round(time.time() - t0, 2),
               "class_list": list(classes.values())}
        summary.append(rec)
        print("k=%d models=%d classes=%d blocked=%d final=%s drat=%s proof_bytes=%s sec=%.1f" % (
            k, nmodels, len(classes), len(blocks), rec["final_solve"], verdict, rec["proof_bytes"], rec["total_seconds"]),
            flush=True)
        for cl in classes.values():
            print("  class canon %s orbit %d rep %s" % (cl["canon"], cl["orbit"], cl["rep"]), flush=True)
    with open(os.path.join(outdir, "summary_k%02d_%02d.json" % (kmin, kmax)), "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
