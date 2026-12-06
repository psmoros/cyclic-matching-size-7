# census/: certified census of reduced size-3 instances without a weakly stable matching (PREREG.md 3.1)

Every file here is a byte-identical copy (sha256 in claim/SHA256SUMS). Sources, relative to WORKSPACE:
- result/ = runs/2026-12-01-2140/attempts/census3-cert/result/: the 3 class representatives K3_00.cyc3, K3_01.cyc3
  (Lerner's kernel H), K3_02.cyc3 (CYC3 format, incomplete lists), the shared checker's logs check3dsm_K3_0*.log
  ("RESULT: NO_STABLE_MATCHING (solver UNSAT)", "drat_trim: s VERIFIED") and their CNFs and proofs proof_K3_0*/.
- out/ = files of runs/2026-12-01-2140/attempts/census3-cert/out/:
  - census3x.txt: exhaustive C enumeration (code/census3x.c), all 2^27 edge sets; census3x_v2.txt: rerun after a
    refactor (byte-identical); reproduce_step1.txt: fresh compile, "IDENTICAL".
  - sat/: SAT enumeration per entry count k = 0..27 (code/satcensus.py): kNN.cnf.gz (final CNF of each k), kNN.drat.gz
    (proofs kept for k = 0..10 and 25..27; the larger ones were verified, their sha256 recorded and deleted),
    kNN.drat_trim.txt (drat-trim output, every k "s VERIFIED"), summary_k*.json (per k: models, classes, final UNSAT,
    drat verdict, CNF and proof sha256). sat_k00_15.log, sat_k16.log, sat_k17.log, sat_k18_27.log: the per-k lines.
  - regen_all.log, regen_all_compare.txt, regen_k16_compare.txt, regen_all.time: full regeneration of all 28 CNFs and
    proofs with identical sha256, drat-trim VERIFIED again; time and peak memory.
  - rechk_reps.txt, rechk_randtest.txt, rechk_certs.txt: second, separately written checks (code/rechk.py, standard
    library); burnside.txt: independent orbit count (code/burnside.c); canon_literature.txt: canonical codes of
    literature kernels (Lerner's kernel H = K3_01); rep_stats.txt: list lengths and family counts of the 3 classes.
- kernel_census_classes/ = runs/2026-12-01-1705/attempts/kernel-census/out/census3_classes/K3_0*.cyc3: the class files
  lens kernel7 used (the earlier census); list for list identical to result/K3_0*.cyc3, only the comments differ.
