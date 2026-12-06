PUBLICATION COPY of claim/REPRODUCE.md made by the package builder (original sha256 d7c3f6336e037db0e874b0f3638385a25f0bded4d2ec64b190e0b3dea440f4e1, in object/SHA256SUMS). Differences from the original, and nothing else: this first line was added, and every occurrence of the temporary-folder prefix (slash, the letters tmp, slash) was replaced by 'TMPDIR/'.
# REPRODUCE (claim KDSMI4). Run from this claim/ folder in a fresh shell. Needs python3 (stdlib), a C compiler,
# python-sat (for part (c) only) and drat-trim (source: Heule et al., MIT licence; any copy; build cc -O2 drat-trim.c).
# Commands adapted from the lens's REPRODUCE (attempts/kdsm-sibling/result/REPRODUCE.md); paths relative to claim/.

## Part (a): k = 4, n = 4, no weakly stable matching
    shasum -a 256 objects/k4dsmi_n4.ksm      # 97a723da327948240e14257e75e3e577942215596ade492378daf256b1fb4202
    cc -O2 -o TMPDIR/enum_kdsmi author_code/enum_kdsmi.c
    TMPDIR/enum_kdsmi objects/k4dsmi_n4.ksm -v              # expect: k=4 n=4 acceptable_families=8 matchings=22 weakly_stable=0
    TMPDIR/enum_kdsmi objects/k4dsmi_n4_padfilled.ksm       # expect: weakly_stable=0
    python3 -I author_code/cert_table.py objects/k4dsmi_n4.ksm   # one blocking family per matching; unblocked=0 (objects/cert_table_k4n4.txt)
    TMPDIR/enum_kdsmi objects/control_drop_m0_w1.ksm -v     # positive control (agent 0 of type 0 drops its entry 1): weakly_stable=2
Saved outputs: outputs/enum_k4n4.txt, outputs/enum_padfilled.txt, outputs/control_enum.txt.

## Part (b): lifts for k = 5..8 (subdivision of the type-1 arcs; proof PROOFS.md P2)
    for m in 1 2 3 4; do python3 -I author_code/subdivide.py objects/k4dsmi_n4.ksm 1 $m TMPDIR/lift$m.ksm; TMPDIR/enum_kdsmi TMPDIR/lift$m.ksm; done
    # expect k=5..8 n=4 acceptable_families=8 matchings=22 weakly_stable=0; compare with objects/lift_k5_n4.ksm .. lift_k8_n4.ksm
Saved output: outputs/lift_checks.txt.

## Part (c): k = 4, n = 3, every instance has a weakly stable matching
    gzip -dc objects/k4n3_sb.cnf.gz > TMPDIR/k4n3.cnf; shasum -a 256 TMPDIR/k4n3.cnf   # 412e127dbb7bbefae79cadfe6e0e30508b4e96eb80bd6835fc69c725892eb011
    python3 author_code/kkernel.py 4 3 --sb --cnf TMPDIR/k4n3_regen.cnf --proof TMPDIR/k4n3.drat   # needs python-sat; result=UNSAT (80.2 s on the author's loaded laptop; peak about 1 GB)
    shasum -a 256 TMPDIR/k4n3_regen.cnf                    # equal to the above
    drat-trim TMPDIR/k4n3.cnf TMPDIR/k4n3.drat               # s VERIFIED (134 s, about 370 MB); the proof is about 340 MB: delete it afterwards
Second, separately written encoding (position variables; author_code/kk2.py), no proof kept:
    python3 author_code/kk2.py 4 3 TMPDIR/kk2 --solver cadical153 --noproof   # kk2 result=UNSAT (117.6 s)
n = 2 (used only for "k = 5: at least 3"): python3 author_code/kk2.py 5 2 TMPDIR/x --solver glucose4, then
drat-trim TMPDIR/x.cnf TMPDIR/x.drat -> UNSAT, s VERIFIED (outputs/kk2_n2_drat.txt holds the K = 4 and K = 5 runs, in
that order). Saved outputs: outputs/kernel_k4_n3_sb.log, outputs/drat_k4n3.log, outputs/proof_k4n3_sha256.txt (proof
sha256 97958488...; the proof itself was deleted), outputs/kk2_k4_n3_noproof.log, outputs/kcegar_k4_n3_crosscheck.log.
(Some saved logs name /tmp scratch files of the author's run; those files no longer exist.)
