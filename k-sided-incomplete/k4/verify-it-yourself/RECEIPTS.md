# RECEIPTS: real output of `sh verify-it-yourself/run_checks.sh` (run by the package builder, from the package folder)

```
OK   object hashes: 34 files listed, 0 mismatched or missing, 0 extra
OK   claim manifest: 26 byte copies, 3 publication copies, 2 withheld, 0 unaccounted
OK   object/SHA256SUMS is a byte copy of object/SHA256SUMS.txt
OK   part (a) k4dsmi_n4.ksm: k=4 n=4 families=8 matchings=22 weakly_stable=0 (expected 8, 22, 0)
OK   part (a) k4dsmi_n4_padfilled.ksm: k=4 n=4 families=8 matchings=22 weakly_stable=0 (expected 8, 22, 0)
OK   part (a) control_drop_m0_w1.ksm: k=4 n=4 families=7 matchings=18 weakly_stable=2 (expected 7, 18, 2)
OK   part (a) cert_table_k4n4.txt: 22 rows, 22 distinct, every named family blocks its matching: True, rows = all matchings: True
OK   part (b) lift_k5_n4.ksm: equals the subdivision built here: True; families=8 matchings=22 weakly_stable=0
OK   part (b) lift_k6_n4.ksm: equals the subdivision built here: True; families=8 matchings=22 weakly_stable=0
OK   part (b) lift_k7_n4.ksm: equals the subdivision built here: True; families=8 matchings=22 weakly_stable=0
OK   part (b) lift_k8_n4.ksm: equals the subdivision built here: True; families=8 matchings=22 weakly_stable=0
OK   part (c) sets of disjoint 4-tuples at n = 3 by size: [1, 81, 648, 216], total 946 (expected 946)
OK   part (c) k4n3_sb.cnf.gz unpacked: sha256 412e127dbb7bbefae79cadfe6e0e30508b4e96eb80bd6835fc69c725892eb011, header 'p cnf 6882 28270'
NOT CHECKED SAT solving and drat-trim (UNSAT of the CNF; proofs not shipped): object/REPRODUCE.md
NOT CHECKED soundness arguments P3-P6 and the subdivision lemma for k > 8: object/PROOFS.md
failures: 0
PASS
```
