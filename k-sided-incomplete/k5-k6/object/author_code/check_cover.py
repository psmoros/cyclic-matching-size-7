#!/usr/bin/env python3
"""Lens kn3-cert. Stdlib re-checker of a cube-and-conquer certificate: reads a run_cubes.py SUMMARY file and its
drat-trim log directory (plain dir or .tar.gz), and checks that (1) the cubes are exactly the 2^j sign patterns of the
given variables (each present, no other cube counted), (2) each has result=UNSAT and drat=VERIFIED in the summary, and
(3) each cube's drat-trim log contains exactly one line starting with "s " and it is "s VERIFIED", and the log has
no WARNING line, no "formula contains empty clause" line, has the "detected empty clause" line, and has the "finished parsing" and "verification time" lines.
usage: check_cover.py SUMMARY LOGDIR_OR_TARGZ VARS [EXPECTED_CLAUSES]
prints COVER_OK j=... cubes=... or COVER_FAIL with the reason."""
import sys, itertools, os, tarfile
summ, logs, vs = sys.argv[1:4]
expect = int(sys.argv[4]) if len(sys.argv) > 4 else None   # clause count drat-trim must report (base + j units)
vs = [int(x) for x in vs.split(',')]
want = {','.join(str(s * v) for s, v in zip(signs, vs)) for signs in itertools.product([1, -1], repeat=len(vs))}
got = {}
for ln in open(summ):
    if 'cube=' not in ln:
        continue
    cube = ln.split('cube=')[1].split()[0]
    ok = ' result=UNSAT ' in ln and ' drat=VERIFIED ' in ln
    got[cube] = got.get(cube, False) or ok
logtext = {}
if logs.endswith('.tar.gz'):
    with tarfile.open(logs) as tf:
        for m in tf.getmembers():
            if m.isfile() and not os.path.basename(m.name).startswith('._'):
                logtext[os.path.basename(m.name)] = tf.extractfile(m).read().decode('utf-8', 'replace')
else:
    for f in os.listdir(logs):
        logtext[f] = open(os.path.join(logs, f)).read()
bad = []
for cube in sorted(want):
    if not got.get(cube):
        bad.append('missing or not verified in summary: ' + cube)
        continue
    name = 'drat_%s.txt' % cube.replace(',', '_').replace('-', 'n')
    t = logtext.get(name)
    if t is None:
        bad.append('no drat log: ' + name)
        continue
    sl = [x.strip() for x in t.splitlines() if x.startswith('s ')]
    if sl != ['s VERIFIED']:
        bad.append('drat log verdict %s: %s' % (sl, name))
    elif expect is not None and ('and %d clauses' % expect) not in t:
        bad.append('drat log does not report %d input clauses: %s' % (expect, name))
    elif 'WARNING' in t or 'formula contains empty clause' in t or 'detected empty clause' not in t or 'finished parsing' not in t or 'verification time' not in t:
        bad.append('drat log has a warning / empty clause / no parse or verification line: ' + name)
extra = sorted(set(got) - want)
if bad:
    print('COVER_FAIL', len(bad), bad[:5])
else:
    print('COVER_OK j=%d cubes=%d all UNSAT with drat-trim s VERIFIED; extra cubes in summary (ignored): %d'
          % (len(vs), len(want), len(extra)))
