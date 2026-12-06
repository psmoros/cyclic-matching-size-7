# Run it yourself

From this folder, in a fresh shell (Python 3.8 or later, standard library only, offline):

    sh verify-it-yourself/run_checks.sh

Expected output (verify-it-yourself/RECEIPTS.md holds the real output): OK lines; NOT CHECKED lines for what needs the
large CNF files, a SAT solver and drat-trim; then `failures: 0` and the last line `PASS`. The full check is
object/REPRODUCE.md (Python 3 with python-sat, drat-trim; about 25 min for the 64 cubes with two workers of about 0.7 GB).
