#!/bin/sh
# Run from the package folder: sh verify-it-yourself/run_checks.sh
# Default: Python standard library only, offline, no SAT solver. PYTHON picks the interpreter.
# Optional: V3R1T4S_KDSMI56_CLAIM=claim folder (large files), V3R1T4S_KDSMI56_DRAT=1 DRAT_TRIM=... SAT_PY=... (drat-trim).
export PYTHONDONTWRITEBYTECODE=1
PY="${PYTHON:-python3}"
"$PY" -B -I verify-it-yourself/check.py
rc=$?
if [ $rc -ne 0 ]; then echo FAIL; exit 1; fi
