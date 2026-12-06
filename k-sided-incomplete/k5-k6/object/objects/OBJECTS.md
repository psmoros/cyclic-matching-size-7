# objects/ (claim KDSMI56)

| file | what | made by | sha256 |
|---|---|---|---|
| k5n3_3k.cnf.gz | k = 5, n = 3, case 3k CNF (complete encoding E1, all 5,428 matching cuts, top units) | author_code/kk_tops.py 5 3 --tops 15 (P5 lens k-n3) | uncompressed 7a27c1c7... (CNF_SHA256.txt) |
| k5n3_c2.cnf.gz | k = 5, n = 3, case C2 CNF (complete encoding E1, all 5,428 cuts, top units, third-agent clause) | author_code/kk_tops.py 5 3 --c2 (P5 lens k-n3) | uncompressed a4250e93... |
| k6n3_3k.cnf.gz | k = 6, n = 3, case 3k CNF (E1 base clauses + top units + the 1,885 cuts of a CEGAR run) | author_code/kcegar_tops.py 6 3 --tops3k, CNF dumped at OUTER_UNSAT (P5 lens k-n3) | uncompressed 5ea20b70... |
| k6n3_c2.cnf.gz | k = 6, n = 3, case C2 CNF (E1 base clauses + top units + third-agent clause + the cuts of a CEGAR run, up to 8 per iteration) | author_code/kcegar_multi.py 6 3 --c2 --multi 8 --stream/--dump (P5 lens k-n3-2) | uncompressed d37b29cb... |
| k6n3_c2_cubes.txt | the 64 cubes (sign patterns of variables 9 18 27 36 45 54) of the k = 6 C2 certificate | this claim (same list as run_cubes.py) | SHA256SUMS.txt |
| lift_k5_n4.ksm | k = 5, n = 4 instance with no weakly stable matching (subdivision lift of k4dsmi_n4.ksm, m = 1) | KDSMI4 claim objects (runs/2026-12-02-1349/claim/objects), byte copy | 7405956f80971cf38c49f8e2210f7dfb72d088b5dbd21149a597b0648f7c2028 |
| lift_k6_n4.ksm | k = 6, n = 4 instance with no weakly stable matching (lift, m = 2) | same | e084d290078b94d4aaecc583b114669c6704f087dd911062ec32e3738f0d2d57 |
| k4dsmi_n4.ksm | the KDSMI4 base instance (k = 4, n = 4) the lifts subdivide | same | 97a723da327948240e14257e75e3e577942215596ade492378daf256b1fb4202 |
| crosscheck_enc2/*.cnf.gz | NOT NEEDED FOR THE CLAIM: the second encoding's k = 5 and k = 6 case C2 CNFs | author_code/enc2.py 5 c2 / 6 c2 --multi 8 (lens kn3-cert) | uncompressed f007492e..., 025c4bff... |

The .cnf.gz files are gzip -n streams (no name, no time stamp); the four certified CNFs are byte copies of the lens's
files, the two cross-check CNFs were re-compressed with gzip -n (same uncompressed bytes, CNF_SHA256.txt). The header
comment line of each lift file names the KDSMI4 lens's working copy of k4dsmi_n4.ksm (out/kfull_k4_n4_t1max4.ksm);
its content is objects/k4dsmi_n4.ksm (KDSMI4 claim, PROOFS.md P2).
.ksm format: first line "k n"; then one line per agent "t i : x1 x2 ..." (agent i of type t lists agents x1, x2, ...
of type t+1 mod k, best first; empty list allowed); '#' starts a comment.
