# Run it yourself

From this folder, in a fresh shell (Python 3.8 or later, standard library only, offline):

    sh verify-it-yourself/run_checks.sh

Expected output (verify-it-yourself/RECEIPTS.md holds the real output): OK lines for the object hashes, the claim
manifest, the three part (a) instances, the certificate table, the four lifts, the 946 count and the CNF hash; NOT
CHECKED lines for what needs a SAT solver and drat-trim; then `failures: 0` and the last line `PASS`.

The full check (the CNF regenerated, refuted by a SAT solver with a DRAT proof, the proof checked by drat-trim) is
object/REPRODUCE.md, run from inside object/ (a C compiler; Python 3 with python-sat; about 1 GB of memory for the solve
with the proof held in memory and about 400 MB for drat-trim; the proof is about 130-340 MB).
