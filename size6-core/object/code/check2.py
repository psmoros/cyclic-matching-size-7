"""check2.py (lens kernel7): second check of a cube certificate with the OTHER encoder: rebuilds the outer clause set
with PREV cegar.py's Outer (pairwise variables, transitivity, prefix constants, shared-aux cuts; written by PREV lens
completion-cegar, independent of cert.py), adds the cube exactly as kcube.py does (sym break unless "nosym", chains,
clauses), cuts every matching of the .mlist, and solves once with CaDiCaL 1.9.5 (cegar.Outer's solver; no proof; the proof-carrying check is
cert.py + drat-trim). Agreement of the two encoders on UNSAT is the second check.
usage: check2.py SKEL CUBEFILE:NAME MLIST"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cegar
from skel import read_skel
from pysat.solvers import Solver
skel, spec, ml = sys.argv[1:4]
path, name = spec.rsplit(':', 1)
cube = next(json.loads(l) for l in open(path) if l.strip() and json.loads(l)['name'] == name)
n, pre = read_skel(skel)
O = cegar.Outer(n, pre)
if not cube.get('nosym'):
    O.break_symmetry()
for g, i, ch in cube.get('chains', []):
    for x, y in zip(ch, ch[1:]):
        lit = O.cmp(g, i, x, y)
        if lit is True:
            continue
        assert lit is not False
        O.add([lit])
for cl in cube.get('clauses', []):
    lits = []; sat = False
    for g, i, x, y in cl:
        lit = O.cmp(g, i, x, y)
        if lit is True:
            sat = True; break
        if lit is False:
            continue
        lits.append(lit)
    if not sat:
        O.add(lits)
cnt = 0
import gzip
if not os.path.exists(ml) and os.path.exists(ml + '.gz'):
    ml = ml + '.gz'
for ln in (gzip.open(ml, 'rt') if ml.endswith('.gz') else open(ml)):
    if ln.startswith('#') or not ln.strip():
        continue
    a, b = ln.split('|'); sig = list(map(int, a.split())); tau = list(map(int, b.split()))
    O.cut([(m, sig[m], tau[sig[m]]) for m in range(n)]); cnt += 1
r = O.s.solve()
print('CHECK2 %s matchings=%d outer_clauses=%d sat=%s' % (name, cnt, O.nclauses, r), flush=True)
