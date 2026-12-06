# PUBLICATION COPY of claim/code/replay.py (author: lens kernel7, run 2026-12-01-2140), made by the package builder.
# Original sha256: 55710a7b121acd3c80b0bcf069b1a434dbb305e66c1b65884f1716bca969c30f (object/SHA256SUMS; object/code/SOURCES.md).
# Differences from the original, and nothing else: (1) these five comment lines were added at the top;
# (2) in the line DRAT = '...', the absolute path of the contributor's workspace root (every character before
# /runs/2026-12-01-2140/tools/drat-trim inside the quotes) was replaced by the literal string WORKSPACE.
"""replay.py (lens kernel7): stdlib-only replay of saved certificates (no SAT solver needed).
For each line of a manifest (tab-separated: SKEL, CUBEFILE:NAME, MLIST, CNF_SHA256, PROOF_GZ):
  1. regenerate the outer CNF with cert.py --nosolve (stdlib code path, separately written from cegar*.py);
  2. compare its sha256 with the recorded one;
  3. gunzip the saved DRUP proof to a temp folder and run RUN/tools/drat-trim CNF PROOF; record the verdict line.
Paths in the manifest are relative to the lens folder.
usage: python3 replay.py MANIFEST.tsv"""
import sys, os, subprocess, hashlib, gzip, shutil, tempfile, json

LENS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAT = 'WORKSPACE/runs/2026-12-01-2140/tools/drat-trim'
man = sys.argv[1]
ok = 0; bad = 0
for ln in open(man):
    if not ln.strip() or ln.startswith('#'):
        continue
    skel, cube, mlist, sha, prf = ln.rstrip('\n').split('\t')
    tmp = tempfile.mkdtemp(prefix='k7replay')
    p = subprocess.run([sys.executable, os.path.join(LENS, 'code', 'cert.py'), os.path.join(LENS, skel),
                        os.path.join(LENS, cube), os.path.join(LENS, mlist), tmp, '--nosolve', '--keep'],
                       capture_output=True, text=True)
    res = json.loads(p.stdout.split('CERT ', 1)[1])
    cnf = os.path.join(tmp, res['cube'] + '.cnf')
    same = res['cnf_sha256'] == sha
    pr = os.path.join(tmp, 'proof.drat')
    with gzip.open(os.path.join(LENS, prf), 'rb') as fi, open(pr, 'wb') as fo:
        shutil.copyfileobj(fi, fo)
    q = subprocess.run([DRAT, cnf, pr], capture_output=True, text=True)
    v = [l for l in q.stdout.splitlines() if l.startswith('s ')]
    verdict = v[-1] if v else 'no verdict'
    good = same and verdict == 's VERIFIED'
    ok += good; bad += not good
    print('REPLAY %s cube=%s matchings=%d cnf_sha_match=%s drat_trim=%s' % (skel, res['cube'], res['matchings'], same, verdict), flush=True)
    shutil.rmtree(tmp)
print('REPLAY_SUMMARY ok=%d bad=%d' % (ok, bad))
