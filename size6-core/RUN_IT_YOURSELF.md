# Run it yourself

From this folder, in a fresh shell (Python 3.8 or later, standard library only, offline):

    sh verify-it-yourself/run_checks.sh

Expected output (verify-it-yourself/RECEIPTS.md holds the real output): OK lines for the object hashes, the claim
manifest accounting, the 3 census classes, the irrelevant-edge sets and cube constraints, and the 6 regenerated cube
CNFs; NOT CHECKED lines for what needs other tools or the large files; then `failures: 0` and the last line `PASS`.

With the large files (object/LARGE_FILES.md) in a folder FOLDER at the same relative paths:

    V3R1T4S_K6CORE_FILES=FOLDER sh verify-it-yourself/run_checks.sh

also checks their sizes and sha256 and that each gzipped cube CNF equals the regenerated one.

The full check (drat-trim on every cube proof, the exhaustive C census, the SAT census, the second encoder, the cover
self-test) is object/REPRODUCE.md, run from inside object/ (a C compiler; Python 3 with python-sat for the SAT steps).
Rebuilding the object: how-we-built-it/COMMANDS.md.
