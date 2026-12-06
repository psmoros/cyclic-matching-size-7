# RECEIPTS: real output of `sh verify-it-yourself/run_checks.sh` (run by the package builder, from the package folder)

```
OK   object hashes: 165 files listed, 0 mismatched or missing, 0 extra
OK   claim manifest: 157 byte copies, 2 publication copies, 2 withheld, 5 large (kept in the claim folder), 0 unaccounted
OK   object/SHA256SUMS is a byte copy of object/SHA256SUMS.txt
OK   withheld files are exactly the two named in author_code/WITHHOLD_IN_PACKAGE.txt: ['author_code/kcegar_multi.py', 'author_code/kcegar_tops.py']
OK   objects/CNF_SHA256.txt states the four certified CNFs as claimed (sha256 and header)
OK   CLAIM.md names the same four CNF sha256 values, headers and lift sha256 values
OK   objects/lift_k5_n4.ksm sha256 7405956f80971cf3...
OK   objects/lift_k6_n4.ksm sha256 e084d290078b94d4...
OK   part (b) objects/lift_k5_n4.ksm: k=5 n=4 families=8 matchings=22 weakly_stable=0 (expected n=4, 8, 22, 0)
OK   part (b) objects/lift_k6_n4.ksm: k=6 n=4 families=8 matchings=22 weakly_stable=0 (expected n=4, 8, 22, 0)
OK   objects/k6n3_c2_cubes.txt: 64 cubes, equal to the 64 sign patterns of [9, 18, 27, 36, 45, 54] in run order
OK   k = 6 case C2 cube cover: 64 of 64 cubes UNSAT in the summary with a strict 's VERIFIED' drat-trim log (1574682 clauses)
OK   strict drat-trim log outputs/k5n3/drat_k5n3_3k_cadical195.txt (301078 clauses)
OK   strict drat-trim log outputs/k5n3/drat_k5n3_c2_cadical195.txt (301064 clauses)
OK   strict drat-trim log outputs/k6n3_3k/drat_k6n3_3k_cadical195.txt (929263 clauses)
NOT CHECKED the certified CNFs themselves (files over 1 MB, object/LARGE_FILES.md; set V3R1T4S_KDSMI56_CLAIM to the claim folder)
NOT CHECKED drat-trim re-verification of the CNFs (needs the CNFs, a SAT solver and drat-trim: object/REPRODUCE.md)
NOT CHECKED the written arguments and the soundness of every clause family (object/PROOFS.md)
failures: 0
PASS
```
