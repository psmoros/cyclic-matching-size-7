#!/usr/bin/env python3
"""Lens kn3-cert. Cube-and-conquer certification driver: for a CNF F and j variables v1..vj, run every one of the 2^j
sign assignments alpha (cube = unit clauses) whose index is = w mod W through stream_cube.py (solve F + alpha with a
streamed DRAT proof into drat-trim). Appends one CUBE_VERDICT line per cube to SUMMARY (resumable: cubes already
VERIFIED in SUMMARY are skipped).  Cover argument: the 2^j cubes are all assignments of v1..vj, so if F + alpha is
refuted for every alpha, F is unsatisfiable.
usage: run_cubes.py CNF VARS W_INDEX W SUMMARY SOLVER CUBE_TLIM LOGDIR [SCRIPT]
"""
import sys, os, subprocess, itertools
cnf, vs, w, W, summ, solver, tlim, logdir = sys.argv[1:9]
script = sys.argv[9] if len(sys.argv) > 9 else 'stream_cube.py'   # stream_cube2.py: gz input, FIFO, no disk copy
w, W, tlim = int(w), int(W), int(tlim)
vs = [int(x) for x in vs.split(',')]
here = os.path.dirname(os.path.abspath(__file__))
PY = 'WORKSPACE/venvs/sat313/bin/python'
DT = 'WORKSPACE/runs/2026-12-02-1638/tools/drat-trim'
done = set()
if os.path.exists(summ):
    for ln in open(summ):
        if 'drat=VERIFIED' in ln:
            done.add(ln.split('cube=')[1].split()[0])
os.makedirs(logdir, exist_ok=True)
for idx, signs in enumerate(itertools.product([1, -1], repeat=len(vs))):
    if idx % W != w:
        continue
    cube = ','.join(str(s * v) for s, v in zip(signs, vs))
    if cube in done:
        continue
    tag = cube.replace(',', '_').replace('-', 'n')
    dlog = os.path.join(logdir, 'drat_%s.txt' % tag)
    r = subprocess.run(['nice', '-n', '10', 'perl', '-e', 'alarm shift; exec @ARGV', str(tlim + 60), PY,
                        os.path.join(here, script), cnf, DT, dlog, solver, str(tlim), cube, 'TMPDIR/kn3c'],
                       capture_output=True, text=True)
    v = [ln for ln in r.stdout.splitlines() if ln.startswith('CUBE_VERDICT')]
    line = v[0] if v else 'CUBE_VERDICT cube=%s solver=%s result=NONE drat=NONE rc=%d' % (cube, solver, r.returncode)
    with open(summ, 'a') as fh:
        fh.write('idx=%d %s\n' % (idx, line))
print('WORKER_DONE', w, flush=True)
