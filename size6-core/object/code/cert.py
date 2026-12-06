# PUBLICATION COPY of claim/code/cert.py (author: lens kernel7, run 2026-12-01-2140), made by the package builder.
# Original sha256: 9958f129932df6e89b371f82aef0a0aee502e184c14abb73ada24ef42f312e00 (object/SHA256SUMS; object/code/SOURCES.md).
# Differences from the original, and nothing else: (1) these five comment lines were added at the top;
# (2) in the line DRAT = '...', the absolute path of the contributor's workspace root (every character before
# /runs/2026-12-01-2140/tools/drat-trim inside the quotes) was replaced by the literal string WORKSPACE.
"""cert.py (lens kernel7, run 2026-12-01-2140). SEPARATELY WRITTEN certificate builder/checker for cube closures; it
shares no code with cegar*.py / kcube.py (own skeleton parser, own variable numbering, own cut encoding).

Statement certified for one cube Q of a skeleton S (prefixes = fixed top ranks, every other rank free):
  every strict completion of S that satisfies SYM (unless the cube says "nosym") and the cube's chains/clauses has a
  weakly stable matching among the matchings listed in MLIST.
CNF (DIMACS):
  * for every agent i of gender g and every unordered pair a<b of agents NOT in i's prefix: variable x = 'i strictly
    prefers a to b'; a prefix agent beats every non-prefix agent; prefix order fixed (constants, folded away);
  * no 3-cycle on any tail triple (two clauses per triple): the models are exactly the strict total orders of the tails;
  * SYM: for h = 0,1,2 let F_h = agents of gender h with an empty prefix that occur in no prefix; agent 0 of gender
    h-1 (a kernel agent) ranks F_h in increasing index order (units on consecutive pairs);
  * cube chains (a1 > a2 > ... for agent i of gender g, units on consecutive pairs) and cube clauses (OR of comparisons);
  * for every listed matching mu: the clause 'some triple (m,w,d) blocks mu', i.e. OR over all triples of
    [m: w > mu(m)] AND [w: d > mu(w)] AND [d: m > mu(d)], with constants folded and one fresh auxiliary per distinct
    conjunction of >= 2 literals (aux -> each literal). A triple with a constant-false comparison is dropped (cannot
    block); a constant-true conjunction makes the cut trivially satisfied (no clause).
  UNSAT of this CNF => no completion in (S, SYM, cube) blocks every listed matching => each such completion has a
  listed matching that is weakly stable. Each cut is sound for any counterexample (in a counterexample EVERY perfect
  matching is blocked), so nothing beyond the CNF's UNSAT is needed.
Solving: CaDiCaL 1.9.5 via python-sat with a DRUP proof; the proof is checked by RUN/tools/drat-trim (separate
program); the verdict line is recorded.  With --nosolve only the CNF is written (and its sha256 printed).
usage: cert.py SKEL CUBE_JSON_LINE_FILE[:NAME] MLIST OUTDIR [--keep] [--nosolve]
  (CUBE file may be a .jsonl; NAME selects the cube by its "name"; a single-cube .json file needs no NAME)"""
import sys, os, json, hashlib, subprocess, time

DRAT = 'WORKSPACE/runs/2026-12-01-2140/tools/drat-trim'


def parse_skel(path):
    rows = []
    with open(path) as fh:
        for raw in fh:
            s = raw.split('#')[0].strip()
            if not s:
                continue
            rows.append([] if s == '-' else list(map(int, s.split())))
    n = rows[0][0]
    if len(rows) != 1 + 3 * n:
        raise SystemExit('skeleton line count wrong')
    pre = [rows[1 + g * n:1 + (g + 1) * n] for g in range(3)]
    for g in range(3):
        for L in pre[g]:
            if len(set(L)) != len(L) or any(not 0 <= a < n for a in L):
                raise SystemExit('bad prefix')
    return n, pre


def load_cube(spec):
    if ':' in spec and not os.path.exists(spec):
        path, name = spec.rsplit(':', 1)
    else:
        path, name = spec, None
    with open(path) as fh:
        txt = fh.read()
    if name is None:
        return json.loads(txt)
    for ln in txt.splitlines():
        if ln.strip():
            c = json.loads(ln)
            if c['name'] == name:
                return c
    raise SystemExit('cube %s not found' % name)


def load_mlist(path, n):
    out = []
    import gzip
    if not os.path.exists(path) and os.path.exists(path + '.gz'):
        path = path + '.gz'
    with (gzip.open(path, 'rt') if path.endswith('.gz') else open(path)) as fh:
        for raw in fh:
            s = raw.strip()
            if not s or s.startswith('#'):
                continue
            left, right = s.split('|')
            sig = list(map(int, left.split())); tau = list(map(int, right.split()))
            if sorted(sig) != list(range(n)) or sorted(tau) != list(range(n)):
                raise SystemExit('not a perfect matching: ' + s)
            out.append((sig, tau))
    return out


class Enc:
    def __init__(self, n, pre):
        self.n, self.pre = n, pre
        self.pos = [[{a: k for k, a in enumerate(pre[g][i])} for i in range(n)] for g in range(3)]
        self.nv = 0
        self.var = {}
        self.cls = []
        for g in range(3):
            for i in range(n):
                tail = [a for a in range(n) if a not in self.pos[g][i]]
                for x in range(len(tail)):
                    for y in range(x + 1, len(tail)):
                        self.nv += 1
                        self.var[(g, i, tail[x], tail[y])] = self.nv
                for x in range(len(tail)):
                    for y in range(x + 1, len(tail)):
                        for z in range(y + 1, len(tail)):
                            a, b, c = tail[x], tail[y], tail[z]
                            ab = self.var[(g, i, a, b)]; bc = self.var[(g, i, b, c)]; ac = self.var[(g, i, a, c)]
                            self.cls.append([-ab, -bc, ac])
                            self.cls.append([ab, bc, -ac])
        self.npair = self.nv
        self.auxmap = {}

    def pref(self, g, i, a, b):
        """True / False / literal for 'agent i of gender g strictly prefers a to b'."""
        if a == b:
            return False
        P = self.pos[g][i]
        if a in P and b in P:
            return P[a] < P[b]
        if a in P:
            return True
        if b in P:
            return False
        if a < b:
            return self.var[(g, i, a, b)]
        return -self.var[(g, i, b, a)]

    def unit_chain(self, g, i, chain):
        for a, b in zip(chain, chain[1:]):
            l = self.pref(g, i, a, b)
            if l is True:
                continue
            if l is False:
                self.cls.append([])  # contradiction: empty clause (cube empty)
                continue
            self.cls.append([l])

    def clause(self, comps):
        lits = []
        for g, i, a, b in comps:
            l = self.pref(g, i, a, b)
            if l is True:
                return
            if l is False:
                continue
            lits.append(l)
        self.cls.append(lits)

    def sym(self):
        n, pre = self.n, self.pre
        F = []
        for h in range(3):
            occurring = set()
            for i in range(n):
                occurring.update(pre[(h + 2) % 3][i])
            F.append([j for j in range(n) if not pre[h][j] and j not in occurring])
        for h in range(3):
            ref_g = (h + 2) % 3
            if len(F[h]) < 2:
                continue
            assert 0 not in F[ref_g], 'reference agent 0 must not be interchangeable'
            self.unit_chain(ref_g, 0, F[h])
        return F

    def cut(self, sig, tau):
        n = self.n
        dog_of_man = [tau[sig[m]] for m in range(n)]
        man_of_dog = [None] * n
        for m in range(n):
            man_of_dog[dog_of_man[m]] = m
        disj = []
        seen = set()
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
                    conj = sorted(set(l for l in (l1, l2, l3) if l is not True))
                    if not conj:
                        return 'trivial'
                    if len(conj) == 1:
                        lit = conj[0]
                    else:
                        key = tuple(conj)
                        lit = self.auxmap.get(key)
                        if lit is None:
                            self.nv += 1
                            lit = self.nv
                            self.auxmap[key] = lit
                            for l in conj:
                                self.cls.append([-lit, l])
                    if lit not in seen:
                        seen.add(lit)
                        disj.append(lit)
        self.cls.append(disj)
        return len(disj)


def main():
    a = sys.argv[1:]
    skel, cubespec, mlist, outdir = a[0], a[1], a[2], a[3]
    os.makedirs(outdir, exist_ok=True)
    n, pre = parse_skel(skel)
    cube = load_cube(cubespec)
    E = Enc(n, pre)
    if not cube.get('nosym'):
        E.sym()
    for g, i, chain in cube.get('chains', []):
        E.unit_chain(g, i, chain)
    for comps in cube.get('clauses', []):
        E.clause(comps)
    M = load_mlist(mlist, n)
    ntriv = 0
    for sig, tau in M:
        if E.cut(sig, tau) == 'trivial':
            ntriv += 1
    name = cube.get('name', 'cube')
    cnf = os.path.join(outdir, name + '.cnf')
    with open(cnf, 'w') as fh:
        fh.write('p cnf %d %d\n' % (E.nv, len(E.cls)))
        for c in E.cls:
            fh.write(' '.join(map(str, c)) + ' 0\n')
    res = dict(cube=name, skel=skel, mlist=mlist, matchings=len(M), trivial_cuts=ntriv, vars=E.nv, clauses=len(E.cls),
               pair_vars=E.npair, cnf_sha256=hashlib.sha256(open(cnf, 'rb').read()).hexdigest())
    if '--nosolve' not in a:
        from pysat.solvers import Solver
        t = time.time()
        s = Solver(name='cadical195', bootstrap_with=E.cls, with_proof=True)
        sat = s.solve()
        res['solver_sat'] = sat
        res['solve_s'] = round(time.time() - t, 2)
        if not sat:
            prf = os.path.join(outdir, name + '.drat')
            with open(prf, 'w') as fh:
                for ln in s.get_proof():
                    fh.write(ln + '\n')
            s.delete()
            p = subprocess.run([DRAT, cnf, prf], capture_output=True, text=True)
            v = [l for l in p.stdout.splitlines() if l.startswith('s ')]
            res['drat_trim'] = v[-1] if v else 'no verdict (exit %d)' % p.returncode
            if '--keep' not in a:
                os.remove(prf)
        else:
            s.delete()
        if '--keep' not in a:
            os.remove(cnf)
    print('CERT ' + json.dumps(res), flush=True)


if __name__ == '__main__':
    main()
