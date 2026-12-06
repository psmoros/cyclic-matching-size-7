"""CEGAR over completions of a skeleton (lens completion-cegar, run 2026-12-01-1705).
Question: does SOME strict completion of the skeleton's prefixes have NO weakly stable matching?
  exists completion C  forall perfect matchings mu  exists family (m,w,d) blocking mu in C.
Outer SAT (CaDiCaL 1.9.5, incremental): for every agent i and every pair {a,b} of agents in i's free tail, a variable
  "i prefers a to b"; no 3-cycles in any tail (= transitive tournament = strict order); prefix comparisons are constants
  (prefix agents beat tail agents, prefix order fixed).
Inner SAT (fresh CaDiCaL per completion): perfect matching x[m,w], y[w,d], z[d,m] (permutation matrices, consistency
  x&y->z), order variables U[i][k] = "i's partner has rank <= k"; stability for each family = ternary clause
  U_m[r_m(w)] v U_w[r_w(d)] v U_d[r_d(m)].
Cut for a stable matching mu: OR over families (m,w,d) of [m: w > mu(m)] & [w: d > mu(w)] & [d: m > mu(d)];
  constant comparisons are folded; each conjunction of >=2 free literals gets ONE auxiliary shared by all cuts
  (key = sorted literal tuple; aux -> each literal).
Verdicts: OUTER_UNSAT = no completion of this skeleton lacks a stable matching (exhaustive for the skeleton);
  FOUND = completion with inner UNSAT (instance written, must be re-checked by check3dsm.py and an independent check);
  CAPPED.
usage: cegar.py SKELFILE --out PREFIX [--time SEC] [--per K] [--phase] [--maxit N] [--sym]
(--sym: interchangeable free agents ordered in the list of agent 0 of the previous gender; sound symmetry break)"""
import sys, os, time, itertools, resource, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skel import read_skel
from pysat.solvers import Solver


def maxrss_mb():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / (1024 * 1024) if sys.platform == 'darwin' else r / 1024


class Outer:
    def __init__(self, n, pre):
        self.n = n
        self.pre = pre
        self.rk = [[[None] * n for _ in range(n)] for _ in range(3)]
        for g in range(3):
            for i in range(n):
                for p, a in enumerate(pre[g][i]):
                    self.rk[g][i][a] = p
        self.tail = [[[a for a in range(n) if self.rk[g][i][a] is None] for i in range(n)] for g in range(3)]
        self.nv = 0
        self.pv = {}
        self.s = Solver(name='cadical195')
        self.nclauses = 0
        for g in range(3):
            for i in range(n):
                T = self.tail[g][i]
                for a, b in itertools.combinations(T, 2):
                    self.nv += 1
                    self.pv[(g, i, a, b)] = self.nv
                for a, b, c in itertools.combinations(T, 3):
                    ab, bc, ac = self.pv[(g, i, a, b)], self.pv[(g, i, b, c)], self.pv[(g, i, a, c)]
                    # forbid a>b>c>a and a<b<c<a
                    self.add([-ab, -bc, ac])
                    self.add([ab, bc, -ac])
        self.aux = {}
        self.nfree = len(self.pv)
        self.nsym = 0

    def break_symmetry(self):
        """Agents of gender h with an empty prefix that appear in no prefix are interchangeable (relabelling them maps
        completions to completions and preserves stable matchings). Sound break: a reference agent r of gender h-1 that
        is NOT itself interchangeable (so no relabelling moves it) ranks them in increasing index order; relabelling one
        gender does not change any list over another gender, so the three breaks are jointly sound."""
        n = self.n
        F = []
        for h in range(3):
            listed = set(a for i in range(n) for a in self.pre[(h - 1) % 3][i])
            F.append([j for j in range(n) if not self.pre[h][j] and j not in listed])
        for h in range(3):
            refs = [i for i in range(n) if i not in F[(h - 1) % 3]]
            if not refs or len(F[h]) < 2:
                continue
            r = refs[0]
            for a, b in zip(F[h], F[h][1:]):
                lit = self.cmp((h - 1) % 3, r, a, b)
                assert not isinstance(lit, bool)
                self.add([lit])
                self.nsym += 1

    def add(self, c):
        self.s.add_clause(c)
        self.nclauses += 1

    def cmp(self, g, i, a, b):
        """literal / True / False for 'agent i (gender g) strictly prefers a to b'."""
        if a == b:
            return False
        ra, rb = self.rk[g][i][a], self.rk[g][i][b]
        if ra is not None and rb is not None:
            return ra < rb
        if ra is not None:
            return True
        if rb is not None:
            return False
        return self.pv[(g, i, a, b)] if a < b else -self.pv[(g, i, b, a)]

    def cut(self, mu):
        """mu = list of (m, w, d). Returns (status, nterms): adds the clause 'some family blocks mu'."""
        n = self.n
        pm = [None] * n; pw = [None] * n; pd = [None] * n
        for (m, w, d) in mu:
            pm[m], pw[w], pd[d] = w, d, m
        # precompute per-agent comparison literals
        L1 = [[self.cmp(0, m, w, pm[m]) for w in range(n)] for m in range(n)]
        L2 = [[self.cmp(1, w, d, pw[w]) for d in range(n)] for w in range(n)]
        L3 = [[self.cmp(2, d, m, pd[d]) for m in range(n)] for d in range(n)]
        disj = set()
        for m in range(n):
            for w in range(n):
                l1 = L1[m][w]
                if l1 is False:
                    continue
                for d in range(n):
                    l2 = L2[w][d]
                    if l2 is False:
                        continue
                    l3 = L3[d][m]
                    if l3 is False:
                        continue
                    lits = tuple(sorted(set(l for l in (l1, l2, l3) if l is not True)))
                    if not lits:
                        return 'always_blocked', 0
                    if len(lits) == 1:
                        disj.add(lits[0])
                        continue
                    a = self.aux.get(lits)
                    if a is None:
                        self.nv += 1
                        a = self.nv
                        self.aux[lits] = a
                        for l in lits:
                            self.add([-a, l])
                    disj.add(a)
        self.add(sorted(disj))
        return 'ok', len(disj)

    def completion(self, model):
        val = set(l for l in model if l > 0)
        lists = []
        for g in range(3):
            lg = []
            for i in range(self.n):
                T = self.tail[g][i]
                wins = {a: 0 for a in T}
                for a, b in itertools.combinations(T, 2):
                    if self.pv[(g, i, a, b)] in val:
                        wins[a] += 1
                    else:
                        wins[b] += 1
                order = sorted(T, key=lambda a: -wins[a])
                # sanity: transitive tournament has distinct win counts
                assert len(set(wins.values())) == len(T)
                lg.append(list(self.pre[g][i]) + order)
            lists.append(lg)
        return lists


_STRUCT = {}


def _structure(n):
    """matching-structure clauses (same for every completion of size n), cached."""
    if n not in _STRUCT:
        nv = [0]
        def new():
            nv[0] += 1
            return nv[0]
        E = [[[new() for j in range(n)] for i in range(n)] for g in range(3)]
        cl = []
        for g in range(3):
            for i in range(n):
                cl.append([E[g][i][j] for j in range(n)])
                cl.append([E[g][j][i] for j in range(n)])
                for a, b in itertools.combinations(range(n), 2):
                    cl.append([-E[g][i][a], -E[g][i][b]])
                    cl.append([-E[g][a][i], -E[g][b][i]])
        X, Y, Z = E
        for m in range(n):
            for w in range(n):
                for d in range(n):
                    cl.append([-X[m][w], -Y[w][d], Z[d][m]])
        _STRUCT[n] = (E, cl, nv[0])
    return _STRUCT[n]


def inner_solver(n, lists, phase=False):
    """Returns (solver, decode) for 'weakly stable perfect matching of complete instance lists'."""
    E, base, top = _structure(n)
    nv = [top]
    def new():
        nv[0] += 1
        return nv[0]
    cl = list(base)
    X, Y, Z = E
    rank = [[[0] * n for _ in range(n)] for _ in range(3)]
    U = [[[0] * n for _ in range(n)] for _ in range(3)]
    for g in range(3):
        for i in range(n):
            L = lists[g][i]
            prev = None
            for k, j in enumerate(L):
                rank[g][i][j] = k
                u = new()
                U[g][i][k] = u
                e = E[g][i][j]
                if prev is None:
                    cl.append([-u, e]); cl.append([-e, u])
                else:
                    cl.append([-u, prev, e]); cl.append([-prev, u]); cl.append([-e, u])
                prev = u
    for m in range(n):
        for w in range(n):
            rm = rank[0][m][w]
            for d in range(n):
                cl.append([U[0][m][rm], U[1][w][rank[1][w][d]], U[2][d][rank[2][d][m]]])
    s = Solver(name='cadical195', bootstrap_with=cl)
    if phase:
        # prefer each agent's top choices (heuristic for cuts with many constant comparisons)
        try:
            s.set_phases([U[g][i][0] for g in range(3) for i in range(n)])
        except Exception:
            pass

    def decode(model):
        val = set(l for l in model if l > 0)
        sig = [next(w for w in range(n) if X[m][w] in val) for m in range(n)]
        tau = [next(d for d in range(n) if Y[w][d] in val) for w in range(n)]
        mu = [(m, sig[m], tau[sig[m]]) for m in range(n)]
        block = [-X[m][sig[m]] for m in range(n)] + [-Y[w][tau[w]] for w in range(n)]
        return mu, block
    return s, decode


def blocking_scan(n, lists, mu):
    rank = [[[0] * n for _ in range(n)] for _ in range(3)]
    for g in range(3):
        for i in range(n):
            for k, j in enumerate(lists[g][i]):
                rank[g][i][j] = k
    pm = {m: w for m, w, d in mu}; pw = {w: d for m, w, d in mu}; pd = {d: m for m, w, d in mu}
    return [(m, w, d) for m in range(n) for w in range(n) for d in range(n)
            if rank[0][m][w] < rank[0][m][pm[m]] and rank[1][w][d] < rank[1][w][pw[w]] and rank[2][d][m] < rank[2][d][pd[d]]]


def write_cyc3(path, n, lists, comment=''):
    with open(path, 'w') as fh:
        for ln in comment.splitlines():
            fh.write('# ' + ln + '\n')
        fh.write('%d\n' % n)
        for g in range(3):
            for L in lists[g]:
                fh.write(' '.join(map(str, L)) + '\n')


def run(skelfile, out, tlimit=600, per=1, phase=False, maxit=10 ** 9, log=print, sym=False):
    n, pre = read_skel(skelfile)
    t0 = time.time()
    O = Outer(n, pre)
    if sym:
        O.break_symmetry()
    log('skeleton %s n=%d free_pair_vars=%d outer_init_clauses=%d build=%.2fs' % (skelfile, n, O.nfree, O.nclauses, time.time() - t0))
    it = 0; nmatch = 0; t_out = 0.0; t_in = 0.0; t_cut = 0.0
    res = None
    while True:
        if time.time() - t0 > tlimit or it >= maxit:
            res = 'CAPPED'
            break
        a = time.time(); ok = O.s.solve(); t_out += time.time() - a
        if not ok:
            res = 'OUTER_UNSAT'
            break
        lists = O.completion(O.s.get_model())
        a = time.time()
        s, decode = inner_solver(n, lists, phase)
        got = 0
        while got < per and s.solve():
            mu, block = decode(s.get_model())
            b = blocking_scan(n, lists, mu)
            assert not b, 'inner matching not stable?'
            t_in += time.time() - a
            c = time.time(); st, nt = O.cut(mu); t_cut += time.time() - c
            a = time.time()
            got += 1; nmatch += 1
            s.add_clause(block)
        s.delete(); t_in += time.time() - a
        it += 1
        if got == 0:
            res = 'FOUND'
            write_cyc3(out + '.found.cyc3', n, lists, 'completion of %s with NO weakly stable matching (cegar.py inner UNSAT)' % skelfile)
            break
        if it % 50 == 0:
            log('  it=%d matchings=%d aux=%d clauses=%d t_outer=%.1f t_inner=%.1f t_cut=%.1f wall=%.1f rss=%.0fMB' % (
                it, nmatch, len(O.aux), O.nclauses, t_out, t_in, t_cut, time.time() - t0, maxrss_mb()))
    summ = dict(skeleton=skelfile, n=n, result=res, iterations=it, matchings=nmatch, aux=len(O.aux),
                outer_clauses=O.nclauses, free_pair_vars=O.nfree, t_outer=round(t_out, 2), t_inner=round(t_in, 2),
                t_cut=round(t_cut, 2), wall=round(time.time() - t0, 2), maxrss_mb=round(maxrss_mb(), 1), per=per, phase=phase, sym_units=O.nsym)
    log('RESULT ' + json.dumps(summ))
    O.s.delete()
    return summ


if __name__ == '__main__':
    a = sys.argv[1:]
    sk = a[0]
    out = a[a.index('--out') + 1]
    tl = float(a[a.index('--time') + 1]) if '--time' in a else 600
    per = int(a[a.index('--per') + 1]) if '--per' in a else 1
    mi = int(a[a.index('--maxit') + 1]) if '--maxit' in a else 10 ** 9
    run(sk, out, tl, per, '--phase' in a, mi, log=lambda s: print(s, flush=True), sym='--sym' in a)
