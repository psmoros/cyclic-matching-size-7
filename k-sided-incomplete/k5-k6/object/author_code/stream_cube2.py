#!/usr/bin/env python3
"""[stream_cube2.py: same as stream_cube.py but the cube CNF reaches drat-trim through a FIFO, not a disk copy.]
Lens kn3-cert (run 2026-12-02-1638). Variant of lens k-n3's stream_drat.py (streaming trick from lens chord6's
regen6s.py): solve CNF + a cube of unit clauses with pysat (glucose4 text proof, or cadical153 binary proof read by
drat-trim with -i), streaming the DRAT proof into drat-trim through a socketpair (the proof never touches disk).
The CNF is read line by line into the solver (no pysat CNF object, so less Python memory). The cube CNF that
drat-trim checks (base CNF + the unit clauses, header count adjusted) is written to a scratch file and deleted after.
usage: stream_cube.py CNF DRATTRIM LOG SOLVER TLIM CUBE [SCRATCHDIR]
  CUBE: comma-separated literals, e.g. "9,-18,27" or "none" for the empty cube.
Prints one line: CUBE_VERDICT cube=... solver=... result=... drat=... solve_s=... total_s=...
"""
import sys, os, socket, subprocess, time
import pysat.solvers as PS
from pysat.solvers import Solver

cnf, drat, log, solver, tlim, cube = sys.argv[1:7]
scratch = sys.argv[7] if len(sys.argv) > 7 else '/tmp'
units = [] if cube == 'none' else [int(x) for x in cube.split(',')]
t0 = time.time()
# cube CNF for drat-trim goes through a named pipe (FIFO): no extra copy of the CNF on disk
import threading, gzip
opn = (lambda: gzip.open(cnf, 'rt')) if cnf.endswith('.gz') else (lambda: open(cnf))
with opn() as fh:
    hdr = fh.readline().split()
assert hdr[:2] == ['p', 'cnf']
nv, nc = int(hdr[2]), int(hdr[3])
tag = (cube.replace(',', '_').replace('-', 'n') if units else 'none')[:120]
ccnf = os.path.join(scratch, 'cubefifo_%d_%s.cnf' % (os.getpid(), tag))
os.mkfifo(ccnf)
def feeder():
    # separate shell process writes header + body + units into the FIFO (no Python thread, no GIL interplay)
    body = ("gzip -dc '%s' | tail -n +2" % cnf) if cnf.endswith('.gz') else ("tail -n +2 '%s'" % cnf)
    # units via printf '%s\n' ARGS (a format string starting with '-' was read as a printf option: fixed 17:33Z)
    ulines = ("; printf '%s\\n' " + ' '.join("'%d 0'" % u for u in units)) if units else ''
    cmd = "{ printf 'p cnf %d %d\\n'; %s%s; } > '%s'" % (nv, nc + len(units), body, ulines, ccnf)
    return subprocess.Popen(['sh', '-c', cmd])
a, b = socket.socketpair()
dlog = open(log, 'w')
dargs = [drat, ccnf, '-t', tlim]
if solver in ('cadical153', 'cadical195'):
    dargs.append('-i')   # binary DRAT: force binary parse (auto-detection misreads it from a pipe)
p = subprocess.Popen(dargs, stdin=b.fileno(), stdout=dlog, stderr=subprocess.STDOUT)
b.close()
print('drat-trim pid', p.pid, 'cube fifo', ccnf, flush=True)
fp = feeder()
wfd = a.detach()
wfile = os.fdopen(wfd, 'w+b', buffering=0)
st0 = os.fstat(wfd)
orig = PS.tempfile.TemporaryFile
PS.tempfile.TemporaryFile = lambda *x, **k: wfile
s = Solver(name=solver, with_proof=True)
PS.tempfile.TemporaryFile = orig
cnt = 0
with opn() as fh:
    fh.readline()
    for ln in fh:
        c = [int(x) for x in ln.split()]
        assert c[-1] == 0
        s.add_clause(c[:-1])
        cnt += 1
for u in units:
    s.add_clause([u])
    cnt += 1
assert cnt == nc + len(units), (cnt, nc, len(units))
t1 = time.time()
sat = s.solve()
solve_s = time.time() - t1
print('vars %d clauses %d solver %s cube %s: %s (solve %.1f s)' % (nv, cnt, solver, cube, 'SAT' if sat else 'UNSAT',
      solve_s), flush=True)
PS.pysolvers.flushpr(s.solver.prfp)
s.delete()
for fd in range(3, 4096):
    try:
        st = os.fstat(fd)
    except OSError:
        continue
    if (st.st_dev, st.st_ino) == (st0.st_dev, st0.st_ino):
        os.close(fd)
p.wait()
dlog.close()
fp.wait()
os.remove(ccnf)
v = [ln.strip() for ln in open(log) if ln.strip().startswith('s ')]
alltxt = open(log).read()
ok = (not sat and v == ['s VERIFIED'] and 'WARNING' not in alltxt and 'formula contains empty clause' not in alltxt and 'detected empty clause' in alltxt)   # strict (17:33Z)
print('CUBE_VERDICT cube=%s solver=%s result=%s drat=%s solve_s=%.1f total_s=%.1f' % (
    cube, solver, 'SAT' if sat else 'UNSAT', 'VERIFIED' if ok else ('|'.join(v) or 'NONE'), solve_s, time.time() - t0),
    flush=True)
