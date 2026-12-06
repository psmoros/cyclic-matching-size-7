# REPRODUCE (claim KDSMI56)

Fresh shell (zsh or bash), run from this claim/ folder. WORKSPACE stands for the author's workspace folder: replace it
by its absolute path in the three lines below. Commands adapted from lens kn3-cert's REPRODUCE
(WORKSPACE/runs/2026-12-02-1638/attempts/kn3-cert/result/REPRODUCE.md) and lens k-n3's
(WORKSPACE/runs/2026-12-02-1149/attempts/k-n3/result/k5n3_cover/REPRODUCE.md).

    export WS=WORKSPACE                                   # the workspace folder (absolute path)
    export VENV=$WS/venvs/sat313                          # Python 3.13 with python-sat (cadical195, glucose4)
    export DT=$WS/runs/2026-12-02-1817/tools/drat-trim    # drat-trim binary (sha256 eaa80479...; source drat-trim.c next to it, sha256 d834b649...)
    cd $WS/runs/2026-12-02-1817/claim
    S=$(mktemp -d)                                        # scratch folder; delete it at the end (rm -rf "$S")

Cap every solver job from outside (pysat CaDiCaL ignores Python timers):
`nice -n 10 /usr/bin/time -l perl -e 'alarm shift; exec @ARGV' SECONDS $VENV/bin/python ...`.
Proofs are streamed from the solver into drat-trim through a socket and never written to disk (pysat's cadical195
writes a binary DRAT proof, so drat-trim runs with -i, forced binary parsing).

## WARNING: drat-trim can print "s VERIFIED" on a corrupted input
Lens kn3-cert found two bugs (since fixed) in its FIFO feeder (stream_cube2.py) that made drat-trim read a corrupted
cube CNF and still print "s VERIFIED": once with "WARNING: early EOF" and "formula contains empty clause" in the log,
once with "c trivial UNSAT" (the proof was not even read). So a log counts only if ALL of these hold: its line
"c parsing input formula with V variables and C clauses" names the CNF's own clause count (header count, plus 6 for a
cube); there is no WARNING line, no "formula contains empty clause" and no "trivial UNSAT"; the lines "finished
parsing", "detected empty clause" and "verification time" are present; the only line starting with "s " is
"s VERIFIED". This shell function checks one log (usage: strict LOG CLAUSES):

    strict() { if grep -q "and $2 clauses" "$1" && ! grep -q -e WARNING -e "formula contains empty clause" -e "trivial UNSAT" "$1" \
      && grep -q "finished parsing" "$1" && grep -q "detected empty clause" "$1" && grep -q "verification time" "$1" \
      && [ "$(grep '^s ' "$1")" = "s VERIFIED" ]; then echo "STRICT_OK $1"; else echo "STRICT_FAIL $1"; fi; }

(Note: the glucose4 drat-trim log of lens k-n3 for the k = 6 case-3k CNF, outputs/k6n3_3k/P5_drat_tops3k_k6n3_glucose4.txt,
has "WARNING: deleted clause on proof line ... does not occur" lines, so it fails this rule; the claim uses the clean
cadical195 log outputs/k6n3_3k/drat_k6n3_3k_cadical195.txt. Every log the claim uses passes it:
outputs/strict_single_logs.txt and outputs/k6n3_c2/check_cover.txt.)

## 0. Hashes (seconds)
    shasum -a 256 -c SHA256SUMS.txt | grep -v ': OK$'        # expect no output
    for f in objects/*.cnf.gz objects/crosscheck_enc2/*.cnf.gz; do echo "$(gzip -dc $f | shasum -a 256 | cut -d' ' -f1)  $f  $(gzip -dc $f | grep -m1 '^p ')"; done
    # expect exactly the lines of objects/CNF_SHA256.txt (7a27c1c7..., a4250e93..., 5ea20b70..., d37b29cb...; f007492e..., 025c4bff...)

## 1. k = 5, case 3k and case C2; k = 6, case 3k (one solver run and one drat-trim run each)
    for c in k5n3_3k k5n3_c2 k6n3_3k; do
      nice -n 10 /usr/bin/time -l perl -e 'alarm shift; exec @ARGV' 1800 $VENV/bin/python author_code/stream_cube2.py \
        objects/$c.cnf.gz $DT $S/drat_$c.txt cadical195 900 none $S
    done
    strict $S/drat_k5n3_3k.txt 301078; strict $S/drat_k5n3_c2.txt 301064; strict $S/drat_k6n3_3k.txt 929263
Expected: one line "CUBE_VERDICT cube=none solver=cadical195 result=UNSAT drat=VERIFIED ..." per CNF and three
STRICT_OK lines. The author's runs: drat-trim verification time 2.684 s (k = 5 3k), 85.111 s (k = 5 C2), 12.825 s
(k = 6 3k); peak memory about 0.23 GB (outputs/k5n3/, outputs/k6n3_3k/). The k = 5 C2 run of the author used
stream_cube.py on the uncompressed CNF (same arguments; gzip -dc the CNF to $S first): either script is fine.
Second solver (optional): gzip -dc objects/k5n3_c2.cnf.gz > $S/k5c2.cnf; $VENV/bin/python author_code/stream_drat.py
$S/k5c2.cnf $DT $S/drat_g.txt glucose4 (glucose4 writes a text proof; expected STREAM_VERDICT VERIFIED, about 100 s).

## 2. k = 6, case C2: the 64-cube certificate
run_cubes.py names the author's paths (publication copy, PUBLICATION_COPIES.txt); make a runnable copy next to
stream_cube.py in the scratch folder:

    gzip -dc objects/k6n3_c2.cnf.gz > $S/F6c2.cnf && shasum -a 256 $S/F6c2.cnf    # d37b29cb..., header p cnf 261846 1574676
    cp author_code/stream_cube.py author_code/stream_cube2.py $S/
    sed -e "s#WORKSPACE/venvs/sat313/bin/python#$VENV/bin/python#" -e "s#WORKSPACE/runs/2026-12-02-1638/tools/drat-trim#$DT#" \
        -e "s#TMPDIR/kn3c#$S#" author_code/run_cubes.py > $S/run_cubes.py
    for w in 0 1; do perl -e 'alarm shift; exec @ARGV' 4800 $VENV/bin/python $S/run_cubes.py $S/F6c2.cnf \
        9,18,27,36,45,54 $w 2 $S/summary.txt cadical195 600 $S/logs & done; wait
    python3 -I author_code/check_cover.py $S/summary.txt $S/logs 9,18,27,36,45,54 1574682
Expected: "COVER_OK j=6 cubes=64 all UNSAT with drat-trim s VERIFIED; extra cubes in summary (ignored): 0". Author's
run: two workers, each about 0.7 GB; sum of cube wall times 1368.6 s, longest cube 176.1 s; drat-trim verification
times sum 1354.77 s, longest 175.806 s (outputs/k6n3_c2/cubes_k6c2_veriftime.txt). The cubes are the lines of
objects/k6n3_c2_cubes.txt (run_cubes.py generates the same 64 patterns). Each cube CNF is the CNF plus 6 unit clauses
(1574682 clauses); stream_cube.py writes it to the scratch folder and deletes it after the cube.
Re-check of the author's saved logs (seconds; output saved in outputs/k6n3_c2/check_cover.txt):

    python3 -I author_code/check_cover.py outputs/k6n3_c2/cubes_k6c2_summary.txt outputs/k6n3_c2/drat_logs.tar.gz 9,18,27,36,45,54 1574682
    python3 -I author_code/check_cover.py outputs/k6n3_c2/cubes_k6c2_summary.txt outputs/k6n3_c2/cube_logs 9,18,27,36,45,54 1574682
    # both: COVER_OK j=6 cubes=64 ...; with a wrong clause count (1574676) the same command prints COVER_FAIL 64 ...

## 3. Part (b): the lifts (seconds)
    for k in 5 6; do python3 -I author_code/indep_check.py objects/lift_k${k}_n4.ksm; done
    # expect: k=5 n=4 acceptable_families=8 matchings=22 weakly_stable=0 witness=None (and the same line for k=6)
    cc -O2 -o $S/enum author_code/enum_kdsmi.c && for k in 5 6; do $S/enum objects/lift_k${k}_n4.ksm; done
    # expect: k=5 n=4 acceptable_families=8 matchings=22 weakly_stable=0 (and k=6)
    python3 -I author_code/subdivide.py objects/k4dsmi_n4.ksm 1 1 $S/l5.ksm; python3 -I author_code/subdivide.py objects/k4dsmi_n4.ksm 1 2 $S/l6.ksm
    # the non-comment lines of $S/l5.ksm and $S/l6.ksm equal those of objects/lift_k5_n4.ksm and lift_k6_n4.ksm
Saved: outputs/lifts/indep_lifts_k5_k6_k7.txt, outputs/lifts/KDSMI4_lift_checks.txt.

## 4. n <= 2 (proof PROOFS.md N2; checks)
    for K in 2 3 4 5; do python3 -I author_code/proof_n2_check.py $K; done   # prescribed_matching_blocked=0 each (K=5: 9765625 instances, minutes)
    python3 -I author_code/bf.py 2 3; python3 -I author_code/bf.py 2 4       # no_weakly_stable=0
    python3 -I author_code/tm.py 2 30                                        # bad_sets=0 for k=1..7; PERIODIC: R_7 == R_5
    clang -O2 -DNN=2 -o $S/tmc2 author_code/tmc.c && $S/tmc2 full 30 $S/n2 && cat $S/n2.log
        # bad=0 for k=1..6; "PERIODIC: R_6 == R_4 (exact text compare); period 2 from t=4" (outputs/n_le_2/tm3c_n2/n2.log)
    python3 -I author_code/replay.py 2 full outputs/n_le_2/tm3c_n2/n2 6 4     # REPLAY_OK (outputs/n_le_2/tm3c_n2/replay_n2.log)

## 5. Regenerating the CNFs (optional; the claim needs only the CNF files and drat-trim)
    $VENV/bin/python author_code/kk_tops.py 5 3 --tops 15 --cnf $S/k5_3k.cnf   # result=UNSAT; sha256 7a27c1c7...
    $VENV/bin/python author_code/kk_tops.py 5 3 --c2 --cnf $S/k5_c2.cnf        # result=UNSAT; sha256 a4250e93...
    # k = 6: author_code/kcegar_tops.py 6 3 --tops3k (CNF dump at OUTER_UNSAT it=1886; 33.9 s, 0.44 GB) and
    # author_code/kcegar_multi.py 6 3 --c2 --multi 8 --stream $S/c2.body --dump $S/k6_c2.cnf (OUTER_UNSAT it=1211,
    # 492.6 s, about 1.06 GB; seed 0, deterministic). These two programs are withheld from any outbox package
    # (author_code/WITHHOLD_IN_PACKAGE.txt); the claim does not need them, only their CNFs.

## 5b. Clause audit of the four certified CNFs (stdlib, minutes)
```
for x in "k5n3_3k 5 3k" "k5n3_c2 5 c2" "k6n3_3k 6 3k" "k6n3_c2 6 c2"; do set -- $x; python3 audit/audit_cnf.py objects/$1.cnf.gz $2 $3 | tail -2; done
```
Expected last lines: "clauses explained N of N" with N = 301078, 301064, 929263, 1574676, then "AUDIT OK ...".
(In zsh, `set -- $x` does not split; run the four commands one by one there.)

## 6. Cross-check (NOT NEEDED FOR THE CLAIM): the second encoding
    $VENV/bin/python author_code/stream_cube2.py objects/crosscheck_enc2/enc2_k5n3_c2.cnf.gz $DT $S/d_e5.txt cadical195 840 none $S
    strict $S/d_e5.txt 197531        # author's run: verification time 51.453 s
    python3 -I author_code/check_cover.py outputs/crosscheck_enc2/cubes_enc2k6c2_summary.txt outputs/crosscheck_enc2/drat_logs_enc2k6c2.tar.gz 9,18,27,36,45,54 1569883
    # COVER_OK j=6 cubes=64 ... (re-running the 64 enc2 cubes: as in section 2 with the enc2 CNF, clause count 1569883,
    # and stream_cube2.py as the 9th argument of run_cubes.py)

Clean up: rm -rf "$S"

Note on section 6: every line of outputs/crosscheck_enc2/drat_enc2_k5n3_c2.txt starts with a carriage return, so a
plain grep for "^s " misses its "s VERIFIED" line; strip carriage returns first (tr -d "\r"). Cross-check only.
