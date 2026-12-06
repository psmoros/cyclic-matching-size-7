#!/bin/sh
# Run from the package folder: sh verify-it-yourself/run_checks.sh
# Python standard library only, offline, no SAT solver. PYTHON picks the interpreter.
# Optional: V3R1T4S_K6CORE_FILES=FOLDER (holding the files of object/LARGE_FILES.md) also checks those files.
export PYTHONDONTWRITEBYTECODE=1
PY="${PYTHON:-python3}"
"$PY" -B -I verify-it-yourself/check.py
rc=$?
if [ $rc -ne 0 ]; then echo FAIL; exit 1; fi
