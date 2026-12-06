#!/usr/bin/env python3
"""Solve a DIMACS CNF with pysat (Glucose 4 or CaDiCaL 1.5.3, proof logging) and stream the DRAT proof straight into
drat-trim's stdin through a socketpair (proof never on disk).  Streaming trick copied from
runs/2026-12-02-0208/attempts/chord6/code/regen6s.py (credit: lens chord6).  Lens k-n3.
usage: stream_drat.py CNF DRATTRIM LOG [SOLVER] [TLIM]"""
import sys, os, socket, subprocess, time
import pysat.solvers as PS
from pysat.solvers import Solver
from pysat.formula import CNF
cnf, drat, log = sys.argv[1:4]
solver = sys.argv[4] if len(sys.argv) > 4 else 'glucose4'
tlim = sys.argv[5] if len(sys.argv) > 5 else '20000'
F = CNF(from_file=cnf)
a, b = socket.socketpair()
dlog = open(log, 'w')
p = subprocess.Popen([drat, cnf, '-t', tlim], stdin=b.fileno(), stdout=dlog, stderr=subprocess.STDOUT)
b.close()
print('drat-trim pid', p.pid, flush=True)
wfd = a.detach()
wfile = os.fdopen(wfd, 'w+b', buffering=0)
st0 = os.fstat(wfd)
orig = PS.tempfile.TemporaryFile
PS.tempfile.TemporaryFile = lambda *x, **k: wfile
t0 = time.time()
s = Solver(name=solver, bootstrap_with=F.clauses, with_proof=True)
PS.tempfile.TemporaryFile = orig
sat = s.solve()
print('vars %d clauses %d solver %s: %s (%.1f s)' % (F.nv, len(F.clauses), solver, 'SAT' if sat else 'UNSAT',
      time.time() - t0), flush=True)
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
v = [ln.strip() for ln in open(log) if ln.strip().startswith('s ')]
print('drat-trim verdict (proof streamed, %.1f s total):' % (time.time() - t0), v, flush=True)
print('STREAM_VERDICT', 'VERIFIED' if (not sat and v == ['s VERIFIED']) else 'FAIL', flush=True)
