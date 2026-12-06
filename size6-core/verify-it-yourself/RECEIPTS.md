# RECEIPTS: real output of `sh verify-it-yourself/run_checks.sh` (run by the package builder, from the package folder)

```
OK       sha256 of all 165 object files equal verify-it-yourself/object_sha256.txt
OK       object/SHA256SUMS (the claim folder's manifest, 174 entries) has sha256 starting 33f3b5af (the package id)
OK       160 object files are byte copies of the claim files listed in object/SHA256SUMS
OK       every claim file is shipped or listed in object/LARGE_FILES.md with its claim sha256 (12 listed)
OK       object/code/cert.py is a disclosed publication copy naming the original's sha256 9958f129932df6e8
OK       object/code/replay.py is a disclosed publication copy naming the original's sha256 55710a7b121acd3c
OK       class K3_00: 16 entries, 9 non-empty lists, reduced, no weakly stable matching, all 16 one-entry deletions have one, orbit 648 (trivial automorphisms), kernel-census copy identical
OK       class K3_01: 16 entries, 9 non-empty lists, reduced, no weakly stable matching, all 16 one-entry deletions have one, orbit 648 (trivial automorphisms), kernel-census copy identical
OK       class K3_02: 16 entries, 9 non-empty lists, reduced, no weakly stable matching, all 16 one-entry deletions have one, orbit 648 (trivial automorphisms), kernel-census copy identical
OK       the orbits of K3_00, K3_01, K3_02 are pairwise disjoint (3 distinct classes)
OK       Lerner's kernel cubes/lerner_kernel_fig8.cyc3 is in the orbit of K3_01
OK       census/result/proof_K3_00: the DRUP proof refutes instance.cnf by reverse unit propagation (7 lemmas)
OK       census/result/proof_K3_01: the DRUP proof refutes instance.cnf by reverse unit propagation (7 lemmas)
OK       census/result/proof_K3_02: the DRUP proof refutes instance.cnf by reverse unit propagation (7 lemmas)
OK       cubes/kernel_only_n6.skel: core on agents 0..2 equals cubes/lerner_kernel_fig8.cyc3 (class K3_01), agents 3..5 free
OK       CORE6_H: 11 non-list core edges, 6 allowed irrelevant-edge sets, maximal [[(0, 1, 2), (0, 2, 0)], [(0, 2, 0), (1, 2, 0)]] = the S fields of its 2 cubes
OK       CORE6_H_S0: 45 chains = exactly (c1), (c2), (c3) for its S and the 3 symmetry sorts (49 pair constraints); skeleton cubes/CORE6_H.skel all free, n = 6
OK       CORE6_H_S1: 45 chains = exactly (c1), (c2), (c3) for its S and the 3 symmetry sorts (49 pair constraints); skeleton cubes/CORE6_H.skel all free, n = 6
OK       cubes/k6_K3_00.skel: core on agents 0..2 equals census/result/K3_00.cyc3, agents 3..5 free
OK       CORE6_K3_00: 11 non-list core edges, 6 allowed irrelevant-edge sets, maximal [[(0, 0, 2), (0, 2, 1)], [(0, 2, 1), (1, 2, 2)]] = the S fields of its 2 cubes
OK       CORE6_K3_00_S0: 45 chains = exactly (c1), (c2), (c3) for its S and the 3 symmetry sorts (49 pair constraints); skeleton cubes/CORE6_K3_00.skel all free, n = 6
OK       CORE6_K3_00_S1: 45 chains = exactly (c1), (c2), (c3) for its S and the 3 symmetry sorts (49 pair constraints); skeleton cubes/CORE6_K3_00.skel all free, n = 6
OK       cubes/k6_K3_02.skel: core on agents 0..2 equals census/result/K3_02.cyc3, agents 3..5 free
OK       CORE6_K3_02: 11 non-list core edges, 6 allowed irrelevant-edge sets, maximal [[(0, 0, 2), (0, 2, 1)], [(0, 2, 1), (1, 2, 2)]] = the S fields of its 2 cubes
OK       CORE6_K3_02_S0: 45 chains = exactly (c1), (c2), (c3) for its S and the 3 symmetry sorts (49 pair constraints); skeleton cubes/CORE6_K3_02.skel all free, n = 6
OK       CORE6_K3_02_S1: 45 chains = exactly (c1), (c2), (c3) for its S and the 3 symmetry sorts (49 pair constraints); skeleton cubes/CORE6_K3_02.skel all free, n = 6
OK       cubes/cubes_all.tsv lists the 6 cubes of the 3 cube files
OK       CORE6_H_S0: CNF regenerated from cubes/CORE6_H.skel + cubes/CORE6_H.jsonl:CORE6_H_S0 + CORE6_H_S0.mlist.gz: 3004 matchings, 23504 vars, 73475 clauses, sha256 7c07c54da0946d06... = cubes_all.tsv, cubes/README.md and the CERT line
RECORDED  CORE6_H_S0: the CERT line records solver_sat=False, drat_trim='s VERIFIED' (not re-run here)
OK       CORE6_H_S1: CNF regenerated from cubes/CORE6_H.skel + cubes/CORE6_H.jsonl:CORE6_H_S1 + CORE6_H_S1.mlist.gz: 2540 matchings, 22444 vars, 69831 clauses, sha256 42c8fc8d5ba5d3a9... = cubes_all.tsv, cubes/README.md and the CERT line
RECORDED  CORE6_H_S1: the CERT line records solver_sat=False, drat_trim='s VERIFIED' (not re-run here)
OK       CORE6_K3_00_S0: CNF regenerated from cubes/CORE6_K3_00.skel + cubes/CORE6_K3_00.jsonl:CORE6_K3_00_S0 + CORE6_K3_00_S0.mlist.gz: 2644 matchings, 22901 vars, 71306 clauses, sha256 d0127f59cfc507dd... = cubes_all.tsv, cubes/README.md and the CERT line
RECORDED  CORE6_K3_00_S0: the CERT line records solver_sat=False, drat_trim='s VERIFIED' (not re-run here)
OK       CORE6_K3_00_S1: CNF regenerated from cubes/CORE6_K3_00.skel + cubes/CORE6_K3_00.jsonl:CORE6_K3_00_S1 + CORE6_K3_00_S1.mlist.gz: 2148 matchings, 22133 vars, 68506 clauses, sha256 577623a55bde4ddc... = cubes_all.tsv, cubes/README.md and the CERT line
RECORDED  CORE6_K3_00_S1: the CERT line records solver_sat=False, drat_trim='s VERIFIED' (not re-run here)
OK       CORE6_K3_02_S0: CNF regenerated from cubes/CORE6_K3_02.skel + cubes/CORE6_K3_02.jsonl:CORE6_K3_02_S0 + CORE6_K3_02_S0.mlist.gz: 2564 matchings, 23335 vars, 72528 clauses, sha256 a541ab569b198150... = cubes_all.tsv, cubes/README.md and the CERT line
RECORDED  CORE6_K3_02_S0: the CERT line records solver_sat=False, drat_trim='s VERIFIED' (not re-run here)
OK       CORE6_K3_02_S1: CNF regenerated from cubes/CORE6_K3_02.skel + cubes/CORE6_K3_02.jsonl:CORE6_K3_02_S1 + CORE6_K3_02_S1.mlist.gz: 2508 matchings, 22992 vars, 71443 clauses, sha256 facd2454f46541e6... = cubes_all.tsv, cubes/README.md and the CERT line
RECORDED  CORE6_K3_02_S1: the CERT line records solver_sat=False, drat_trim='s VERIFIED' (not re-run here)
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_H_S0/CORE6_H_S0.cnf.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_H_S1/CORE6_H_S1.cnf.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_H_S1/CORE6_H_S1.drat.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_K3_00_S0/CORE6_K3_00_S0.cnf.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_K3_00_S1/CORE6_K3_00_S1.cnf.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_K3_00_S1/CORE6_K3_00_S1.drat.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_K3_02_S0/CORE6_K3_02_S0.cnf.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_K3_02_S1/CORE6_K3_02_S1.cnf.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): cubes/CORE6_K3_02_S1/CORE6_K3_02_S1.drat.gz
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): scout/abs_2107.10102.html
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): scout/gh_atashbar_repo.html
NOT CHECKED (large file not shipped; set V3R1T4S_K6CORE_FILES to a folder holding it): scout/hexagon_2612.00098.html
NOT CHECKED (needs drat-trim and the cube proofs, none of which is shipped: 3 are in the claim folder, listed in object/LARGE_FILES.md, and all 6 have their sha256 in cubes/README.md; any proof can be regenerated with a SAT solver): UNSAT of the 6 cube CNFs, object/REPRODUCE.md steps C and D1
NOT CHECKED (needs a C compiler): the exhaustive census of all 2^27 size-3 edge sets and the orbit count, object/REPRODUCE.md steps A1 and A4; this script checks only the 3 class representatives
NOT CHECKED (needs python-sat and drat-trim): the SAT census per entry count, object/REPRODUCE.md step A2 (its CNFs, kept proofs and verdict lines are shipped in object/census/out/sat/ and hashed above)
NOT CHECKED (needs python-sat): the second encoder, object/REPRODUCE.md step D2
NOT CHECKED (author code, not run here): the randomized cover self-test, object/REPRODUCE.md step E
NOT CHECKED (a written argument, read it): coverage.md steps 1, 2 and 5 (finding the core, relabelling, sorts)
failures: 0
PASS
```
