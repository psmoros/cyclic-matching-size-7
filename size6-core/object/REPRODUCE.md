# REPRODUCE: K6CORE from a fresh shell

Machine: macOS with clang and python3 (standard library). WORKSPACE is the workspace root (the folder that holds
runs/ and venvs/); VENV is WORKSPACE/venvs/sat313 (Python 3.13 with python-sat), needed only in steps A2, C2 and D2.
All paths below are relative to claim/. Expected output lines are copied from saved outputs (the file is named
with each). A scratch folder is made with mktemp; nothing is written inside claim/.

    cd "$WORKSPACE/runs/2026-12-02-0219/claim"
    VENV="$WORKSPACE/venvs/sat313"
    W="$(mktemp -d)"
    shasum -a 256 -c SHA256SUMS | grep -v ': OK$'    # prints nothing if every file in claim/ is intact

drat-trim prints a carriage return before "s VERIFIED"; every command below filters its output through
`tr '\r' '\n'` before grep.

## A. Census of reduced size-3 instances without a weakly stable matching (PREREG.md 3.1)
Layout for the two census scripts that find drat-trim at code/../../../tools/drat-trim relative to themselves:

    mkdir -p "$W/run/tools" "$W/run/attempts/census/code"
    clang -O2 -o "$W/run/tools/drat-trim" checker/drat-trim.c
    cp code/satcensus.py code/rechk.py "$W/run/attempts/census/code/"

(Instead of building it, the workspace binary WORKSPACE/runs/2026-12-02-0219/tools/drat-trim may be copied there.)

A1. Exhaustive C enumeration over all 2^27 edge sets (about 10 s, 4 MB):

    clang -O2 -Wall -o "$W/census3x" code/census3x.c
    "$W/census3x" > "$W/census3x.txt" && cmp "$W/census3x.txt" census/out/census3x.txt && echo IDENTICAL
    for f in K3_00 K3_01 K3_02; do "$W/census3x" canon census/result/$f.cyc3; done

Expected: IDENTICAL; the file census/out/census3x.txt contains
"# census3x: reduced labelled edge sets 1614530, edge-set orbits 3219, sum of orbit sizes 1614530 (equal, OK)",
"k=16 182196 338 182196 114432 3 3" (every other k row ends "0 0"),
"# total orderings examined 54345898, unsolvable orderings 3, classes 3", three "class" lines with
"entries 16 aut 1 labelled_copies 648", and "# labelled unsolvable reduced instances (orbit-stabilizer) 1944".
The canon lines (as recorded in census/out/canon_literature.txt for the same lists):
"canon 000118e04bb41389 entries 16 aut 1 lists [0,1] [1,2] [0] [0,2,1] [2,1] [0] [1,2] [1,0] [0]",
"canon 000118e04bd81389 entries 16 aut 1 lists [0,1] [1,2] [0] [1,0,2] [2,1] [0] [1,2] [1,0] [0]",
"canon 000118e04be41389 entries 16 aut 1 lists [0,1] [1,2] [0] [0,1,2] [2,1] [0] [1,2] [1,0] [0]".
Note: the k = 0 row "k=0 1 1 1 1 0 0" is the empty edge set; the earlier census of lens kernel-census did not count
it (its totals are 1614529 / 3218 / 54345897).

A2. SAT enumeration, one CNF per entry count k = 0..27, drat-trim on every final UNSAT (about 494 s; 844 MB peak
memory, census/out/regen_all.time):

    mkdir -p "$W/c3prf" "$W/c3sat"
    PROOFDIR="$W/c3prf" "$VENV/bin/python" "$W/run/attempts/census/code/satcensus.py" "$W/c3sat" 0 27 | tee "$W/c3sat.log"
    python3 -I -c 'import json,glob,sys; a={r["k"]:r for f in glob.glob(sys.argv[1]+"/summary_k*.json") for r in json.load(open(f))}; b={r["k"]:r for f in glob.glob("census/out/sat/summary_k*.json") for r in json.load(open(f))}; print("identical cnf and proof sha256:", sum(a[k]["cnf_sha256"]==b[k]["cnf_sha256"] and a[k]["proof_sha256"]==b[k]["proof_sha256"] for k in range(28)), "of 28")' "$W/c3sat"

Expected per k (census/out/sat_k00_15.log, sat_k16.log, sat_k17.log, sat_k18_27.log): "final=UNSAT drat=s VERIFIED"
for every k; "k=16 models=3 classes=3 blocked=1944 final=UNSAT drat=s VERIFIED proof_bytes=66523711"; models=0 for
every other k. Last command: "identical cnf and proof sha256: 28 of 28" (the same comparison was saved as
census/out/regen_all_compare.txt: "all 28 entry counts: regenerated CNF and proof sha256 identical to the recorded
ones, drat-trim VERIFIED again: True"). Without the regeneration, the stored CNFs census/out/sat/kNN.cnf.gz and the
kept proofs (k = 0..10, 25..27) can be checked directly with drat-trim.

A3. Standard-library re-checks (no python-sat):

    python3 -I "$W/run/attempts/census/code/rechk.py" reps census/result
    python3 -I "$W/run/attempts/census/code/rechk.py" certs census/out/sat | tail -2
    python3 -I "$W/run/attempts/census/code/rechk.py" randtest 20000 35 "$W/census3x"

Expected (census/out/rechk_reps.txt): "K3_00 entries 16 reduced True stable_matching False orbit 648 canon
000118e04bb41389 expected OK nonempty_lists 9 single_deletions 16 with_stable 16", the same for K3_01 (canon
000118e04bd81389) and K3_02 (canon 000118e04be41389), and "orbits K3_00 K3_01 disjoint True" (and the two other
pairs). certs (census/out/rechk_certs.txt): "classes found (k, canon): [(16, '000118e04bb41389'), (16,
'000118e04bd81389'), (16, '000118e04be41389')]" and "census statement holds per records: True". randtest
(census/out/rechk_randtest.txt): "randtest instances 27776 (random 20000 + rep images and their one-entry mutants
7776) brute_solvable 24926 brute_unsolvable 2850 mismatches 0".

A4. Independent orbit count (about 13 s):

    clang -O2 -Wall -o "$W/burnside" code/burnside.c && "$W/burnside" | cmp - census/out/burnside.txt && echo IDENTICAL

Expected: IDENTICAL; first line of census/out/burnside.txt: "burnside: |G| 648 reduced_labelled 1614530 sum_fix
2085912 orbits 3219 remainder 0".

## B. Regenerate each cube CNF and compare its sha256 (standard library, a few seconds per cube)

    mkdir -p "$W/cnf"
    grep -v '^#' cubes/cubes_all.tsv | while IFS="$(printf '\t')" read -r c sk cf ml sha; do
      python3 -I code/cert.py "$sk" "$cf" "$ml" "$W/cnf" --nosolve --keep > "$W/cnf/$c.cert"
      got=$(shasum -a 256 "$W/cnf/$c.cnf" | cut -d' ' -f1)
      if [ "$got" = "$sha" ]; then echo "$c CNF_SHA_MATCH"; else echo "$c CNF_SHA_DIFFER $got"; fi
      gzip -dc "cubes/$c/$c.cnf.gz" | cmp - "$W/cnf/$c.cnf" && echo "$c same as the saved CNF"
    done

Expected: "CNF_SHA_MATCH" and "same as the saved CNF" for all 6 cubes. The sha256 values are those of the CERT lines
in cubes/verdicts/cert_CORE6_*.txt (for example CORE6_H_S0: "cnf_sha256":
"7c07c54da0946d06e34d408b02804451c1a7a3f41053ff696a4f1b0edcbf4124", "vars": 23504, "clauses": 73475).

## C. drat-trim on each proof
C1. The 3 included proofs (about 30 to 35 s and 125 MB each):

    for c in CORE6_H_S1 CORE6_K3_00_S1 CORE6_K3_02_S1; do
      gzip -dc "cubes/$c/$c.drat.gz" > "$W/$c.drat"
      echo "$c $("$W/run/tools/drat-trim" "$W/cnf/$c.cnf" "$W/$c.drat" | tr '\r' '\n' | grep '^s ')"
      rm -f "$W/$c.drat"
    done

Expected: "s VERIFIED" for each (cubes/verdicts/cert_CORE6_*.txt: "drat_trim": "s VERIFIED").

C2. The 3 proofs not included (over 20 MB gzipped; sha256 of the saved proofs in cubes/README.md): regenerate a proof
and check it. code/cert.py without --nosolve solves the regenerated CNF with CaDiCaL 1.9.5, writes the proof and runs
drat-trim (at the absolute path WORKSPACE/runs/2026-12-01-2140/tools/drat-trim written in the file); python-sat holds
the whole proof in memory first (uncompressed sizes 93, 169 and 111 MB), so expect well over 1 GB of memory:

    "$VENV/bin/python" code/cert.py cubes/CORE6_H.skel cubes/CORE6_H.jsonl:CORE6_H_S0 cubes/CORE6_H_S0/CORE6_H_S0.mlist "$W/regen" --keep
    "$VENV/bin/python" code/cert.py cubes/CORE6_K3_00.skel cubes/CORE6_K3_00.jsonl:CORE6_K3_00_S0 cubes/CORE6_K3_00_S0/CORE6_K3_00_S0.mlist "$W/regen" --keep
    "$VENV/bin/python" code/cert.py cubes/CORE6_K3_02.skel cubes/CORE6_K3_02.jsonl:CORE6_K3_02_S0 cubes/CORE6_K3_02_S0/CORE6_K3_02_S0.mlist "$W/regen" --keep

Expected (cubes/verdicts/cert_CORE6_H.txt, cert_CORE6_K3_00.txt, cert_CORE6_K3_02.txt): a CERT line with the cube's
cnf_sha256 (cubes/README.md), "solver_sat": false and "drat_trim": "s VERIFIED"; the saved runs took "solve_s" 28.8
(H_S0), 73.4 (K3_00_S0) and 42.21 (K3_02_S0) seconds. Any other solver that writes a DRAT proof may be used on
"$W/cnf/CORE6_*_S0.cnf" from step B instead, followed by "$W/run/tools/drat-trim" CNF PROOF.

## D. Replays
D1. Standard-library replay (cert.py --nosolve regenerates each CNF, sha256 compared, drat-trim on the saved proof;
replay.py uses claim/ as the root of the manifest paths and the absolute drat-trim path written in it):

    python3 -I code/replay.py cubes/manifest_claim.tsv

Expected (cubes/verdicts/replay_claim_manifest.txt, the output of this exact command in the claim builder's test
run; the same verdicts as the lines for these 3 cubes in cubes/verdicts/replay_core6.txt, which name lens-relative
skeleton paths):
"REPLAY cubes/CORE6_H.skel cube=CORE6_H_S1 matchings=2540 cnf_sha_match=True drat_trim=s VERIFIED",
"REPLAY cubes/CORE6_K3_00.skel cube=CORE6_K3_00_S1 matchings=2148 cnf_sha_match=True drat_trim=s VERIFIED",
"REPLAY cubes/CORE6_K3_02.skel cube=CORE6_K3_02_S1 matchings=2508 cnf_sha_match=True drat_trim=s VERIFIED",
"REPLAY_SUMMARY ok=3 bad=0".

D2. Second encoder (python-sat; one solve per cube, no proof):

    for X in H K3_00 K3_02; do for S in S0 S1; do
      "$VENV/bin/python" code/check2.py cubes/CORE6_$X.skel cubes/CORE6_$X.jsonl:CORE6_${X}_$S cubes/CORE6_${X}_$S/CORE6_${X}_$S.mlist
    done; done

Expected (cubes/verdicts/check2_core6.txt): "CHECK2 CORE6_H_S0 matchings=3004 outer_clauses=73475 sat=False",
"CHECK2 CORE6_H_S1 matchings=2540 outer_clauses=69831 sat=False", "CHECK2 CORE6_K3_00_S0 matchings=2644
outer_clauses=71306 sat=False", "CHECK2 CORE6_K3_00_S1 matchings=2148 outer_clauses=68506 sat=False", "CHECK2
CORE6_K3_02_S0 matchings=2564 outer_clauses=72528 sat=False", "CHECK2 CORE6_K3_02_S1 matchings=2508
outer_clauses=71443 sat=False".

## E. Cover self-test (positive and negative controls; standard library)

    python3 -I code/test_core_cover.py cubes/kernel_only_n6.skel cubes/CORE6_H.jsonl 2000 1
    python3 -I code/test_core_cover.py cubes/k6_K3_00.skel cubes/CORE6_K3_00.jsonl 2000 1
    python3 -I code/test_core_cover.py cubes/k6_K3_02.skel cubes/CORE6_K3_02.jsonl 2000 1

Expected (coverage_tests/test_core_cover_seed1.txt, the output of these exact commands in the claim builder's test
run; the lens's own run, coverage_tests/test_core_cover.txt, did not record its seed): "TEST_CORE_COVER
cubes/kernel_only_n6.skel allowed_sets=6 relevant_nonlist=8 positives_covered=2000/2000
negatives_rejected=2000/2000", and the same counts for cubes/k6_K3_00.skel and cubes/k6_K3_02.skel.

## F. Clean up

    rm -rf "$W"
