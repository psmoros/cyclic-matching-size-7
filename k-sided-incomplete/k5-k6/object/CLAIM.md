# CLAIM KDSMI56 (lead of charter quarry Q35 cyclic-3dsm-smallest-counterexample; hunting run 2026-12-02-1638, claim folder 2026-12-02-1817)

target id: cyclic-3dsm-smallest-counterexample (lead KDSMI56, PREREG.v2.md of runs/2026-12-02-1638; a lead result under the charter's FOLLOW THE BREAKTHROUGH rule, not a rung of the Q35 ladder)

## One sentence
For k = 5 and for k = 6, the least number n of agents per type for which k-DSMI-CYC has an instance with no weakly
stable matching is exactly 4.

## Model (BRIEF.md section 1(b) of the run, KDSMI4's PREREG.v2 wording, quoted)
"Model: cyclic k-dimensional stable matching with incomplete lists (k-DSMI-CYC) as in Lam and Plaxton (Theory of
Computing Systems 2022, section 2.1): k agent types in a cycle, n agents per type (types may contain agents whose
lists are empty or who appear on no list, as Lam and Plaxton allow by padding), each agent has a strict list over a
subset of the next type; a matching is a set of agent-disjoint families in which every agent lists its successor; an
unmatched agent prefers every agent on its list; a family blocks a matching if every member strictly prefers its
successor in the family to its partner in the matching; a matching is weakly stable if no family blocks it."

## The open question (SOURCES.md)
E. Yu. Lerner and R. E. Lerner, "Minimal instances with no weakly stable matching for three-sided problem with cyclic
incomplete preferences", arXiv 2101.08223v2 (21 Jul 2021), final section (section 5): "Therefore, for any k > 2, we
have constructed an instance of problem k-DSMI-CYC with n = 5 with no stable matching (where lists of preferences of
two women, two men, and two dogs that are not shown in Fig. 2 can be arbitrary). The question about the existence of
such counterexamples for n = 3 and n = 4 still remains open." (Text checked against the PDF copy of v2, sha256
f7e5020471821174650b9ffe3c8cecf8e98e77a789e7b9fe08eb142c8c31f76d; pdftotext renders the name as "kDSMI-CYC".)
Status page: https://arxiv.org/abs/2101.08223, fetched 2026-12-02T16:42:14Z, HTTP 200, data file
data/arxiv_2101.08223_abs.html of run 2026-12-02-1638, sha256
49d572515eee7406c0b5e305c7034b3dacb27088629c34bcd47a259f87c25cdb (versions v1 20 Jan 2021 and v2 21 Jul 2021 only).
Earlier answers: KDSMI4 (V3R1T4S lead result, claim folder runs/2026-12-02-1349/claim) settled n = 4 for every
k >= 4 (subdivision lift) and n = 3 for k = 4. This claim settles n = 3 for k = 5 and k = 6 only.

## Claim (PREREG.v2.md section 1)
For k = 5 and for k = 6, the least number n of agents per type for which k-DSMI-CYC has an instance with no weakly
stable matching is exactly 4. That is:
(a) for k = 5 and k = 6, every k-DSMI-CYC instance with n <= 3 agents per type has a weakly stable matching
    (agents with empty lists or on no list allowed, as in the model). PROOFS.md:
    - n <= 2, every k: the hand proof N2 (steps N2.0-N2.3 with F1-F6), with exhaustive checks for k = 2..5
      (outputs/n_le_2/) and two transfer-monoid programs (outputs/n_le_2/tm_n2.log, outputs/n_le_2/tm3c_n2/);
      fewer than 3 agents per type: padding (PROOFS.md PAD).
    - n = 3: the reduction R3 (PROOFS.md S1-S4) leaves two cases, 3k and C2; for each k in {5, 6} and each case a
      CNF whose every clause family is sound (PROOFS.md E1) is refuted, drat-trim "s VERIFIED":
      | k | case | object | sha256 of the uncompressed CNF | header | drat-trim |
      |---|---|---|---|---|---|
      | 5 | 3k | objects/k5n3_3k.cnf.gz | 7a27c1c78fd4a4f080955393b1830a0b7a4ebe0c1c6708d34a86ed2cc6c0b056 | p cnf 59229 301078 | s VERIFIED, 2.684 s (outputs/k5n3/drat_k5n3_3k_cadical195.txt) |
      | 5 | C2 | objects/k5n3_c2.cnf.gz | a4250e93bef14620b21596d888623677423682db65d835062630db9d2cad542d | p cnf 59229 301064 | s VERIFIED, 85.111 s (outputs/k5n3/drat_k5n3_c2_cadical195.txt) |
      | 6 | 3k | objects/k6n3_3k.cnf.gz | 5ea20b70833500d9204837d6662dccac77ddaec2690e7dc7119786a7117188f1 | p cnf 154698 929263 | s VERIFIED, 12.825 s (outputs/k6n3_3k/drat_k6n3_3k_cadical195.txt) |
      | 6 | C2 | objects/k6n3_c2.cnf.gz | d37b29cb9c9844f016d23ff9ddf927f6747d9c4b12023aa9681f6d3135bcde4f | p cnf 261846 1574676 | 64 cubes (objects/k6n3_c2_cubes.txt), each s VERIFIED; cover checked (outputs/k6n3_c2/check_cover.txt: COVER_OK j=6 cubes=64); sum of verification times 1354.77 s, longest 175.806 s |
      The k = 5 CNFs and the k = 6 case-3k CNF were also verified earlier with glucose4 proofs (outputs/k5n3/P5_*,
      outputs/k6n3_3k/P5_*; see outputs/INDEX.md for the WARNING lines in the k = 6 glucose4 log).
    - Cross-check, NOT NEEDED FOR THE CLAIM: a second, separately written encoding (author_code/enc2.py) refutes case
      C2 at k = 5 (drat-trim s VERIFIED) and at k = 6 (64 cubes, each s VERIFIED, COVER_OK) (objects/crosscheck_enc2/,
      outputs/crosscheck_enc2/).
(b) for k = 5 and k = 6 there is an instance with n = 4 and no weakly stable matching: objects/lift_k5_n4.ksm (sha256
    7405956f80971cf38c49f8e2210f7dfb72d088b5dbd21149a597b0648f7c2028) and objects/lift_k6_n4.ksm (sha256
    e084d290078b94d4aaecc583b114669c6704f087dd911062ec32e3738f0d2d57), the subdivision lifts (PROOFS.md LIFT) of
    KDSMI4's instance objects/k4dsmi_n4.ksm. Each has 8 acceptable families and 22 matchings (the empty matching
    included) and none is weakly stable: exhaustive enumeration by author_code/indep_check.py, which shares no code
    with the generator (outputs/lifts/indep_lifts_k5_k6_k7.txt), and by KDSMI4's author_code/enum_kdsmi.c
    (outputs/lifts/KDSMI4_lift_checks.txt).
Population: k in {5, 6}, every instance with n <= 3.

## Labels
- (a), n <= 2: PROVED-HERE in the claim's sense (hand proof written by lens k-n3 of run 2026-12-02-1149, restated in
  PROOFS.md N2 with every step labelled); its finite checks are NUMERICAL (exhaustive for k = 2..5); the two
  transfer-monoid runs are computer checks for all k (supporting, not the basis).
- (a), n = 3: PROVED-HERE, computer-assisted (R3, PROOFS.md S1-S4; soundness of every clause family, PROOFS.md E1 and
  CUBE; four drat-trim-verified refutations, one through a 64-cube cover).
- (b): NUMERICAL, exact (exhaustive enumeration of two finite instances); the lift construction is PROVED-HERE
  (PROOFS.md LIFT, KDSMI4's P2).
- Trusted tools (KNOWN): drat-trim; the SAT solvers only produce proofs and are not trusted.

## Credits
- C.-K. Lam and C. G. Plaxton (the model k-DSMI-CYC, padding with empty-list agents; the subdivision device used in part
  (b): a dedicated chain of single-entry dummy agents for each list entry, with the one-to-one correspondence of
  families, matchings and blocking families, their section 3.1 and Lemma 1; PROOFS.md LIFT restates that lemma for a
  base of any dimension k and with one chain per entry of one type only (at most n chains), the economy Lerner and
  Lerner used for their n = 5 instances).
- E. Yu. Lerner and R. E. Lerner (the question; the k = 3 analysis that PROOFS.md N2 and R3 generalise to k types: n <= 2
  always solvable (their Theorem 1, whose proof splits the cycles of the rank-1 "basic subgraph" into lengths 3 and 6;
  N2's k-cycle / 2k-cycle split follows it, and N2's family in step F6 at k = 3 is their family (v0, v4, v2)); their
  Lemma 1 (only acceptable entries and their order matter), close to R3 step S1; their section 4 classification of
  the basic subgraph at n = 3 ("either a cycle of length 9, or a cycle of length 6 with three edges that lead to this
  cycle"), of which R3 step S3 (one 3k-cycle, or one 2k-cycle) is the k-type form, and their report that the 9-cycle
  basic graph gave no counterexample at k = 3 (the analogue of case 3k); the top-family reduction to n = 2 at k = 3
  (their section 4); the subdivision construction for k > 3, which they describe as "some development of ideas
  proposed in the paper [6]" (Lam and Plaxton)).
- E. Boros, V. Gurvich, S. Jaslar and D. Krasner (Discrete Math. 289 (2004) 1-10), as reported in Lerner and Lerner's
  introduction: with COMPLETE lists a weakly stable matching always exists when n <= k. So part (a) restricted to
  complete lists (n <= 3, k = 5, 6) is that published theorem; the new share of part (a) is the instances with
  incomplete lists.
- K. Pashkovich and L. Poirrier (Optimization Letters 2020; arXiv 1807.05638v2, section 2): the SAT formulation that
  encoding E1 extends. Their formula F := F_ord AND F_z AND F_stab is satisfiable iff some complete 3-DSM-CYC instance
  of size n has no stable matching: order variables x_{a,b,b'} (one explicit variable per pair, the other its negation)
  with transitivity clauses (F_ord); an auxiliary variable z_{M,a,b,c} for every matching M and every potential
  blocking triple in B(M), which implies the three strict preferences (F_z); one clause per matching, the OR of its z
  variables (F_stab). E1 (PROOFS.md) has the same skeleton (E1-a order clauses, E1-d blocking implications, E1-e one
  clause per matching over the families that could block it). What E1 adds: k types and incomplete lists (listing
  variables L with "listed before unlisted", the S variables, the acceptability literals in each matching clause),
  blocking variables B shared across matchings, top units from the normal forms of R3, and the CEGAR choice of which
  matchings get a clause. Also the top-family argument used in R3 step S2 (their Remark 5, "which already appeared in
  [6]", [6] = Eriksson, Sjostrand and Strimling, whose section 7.3 removes such a triple "for a while").
- Further neighbours, named for completeness: P. Biro and E. McDermid (Algorithmica 2010), the incomplete-list model
  3-DSMI-CYC (NP-completeness of deciding whether a weakly stable matching exists), as reported by Lam and Plaxton;
  Hofbauer, as quoted by Lam and Plaxton: with COMPLETE lists every k-DSM-CYC instance with at most k + 1 agents
  per type (k >= 3) has a weakly stable matching (this contains the Boros et al. statement above); D. Gale and
  L. Shapley (1962): N2 at k = 2 is their theorem with incomplete lists.
- KDSMI4 (V3R1T4S lead result, runs/2026-12-02-1349/claim): the k = 4 instance, the subdivision lifts
  lift_k5_n4.ksm and lift_k6_n4.ksm and their proof (P2), the encoding E1 (kkernel.py of lens kdsm-sibling).
- Lenses of run 2026-12-02-1149: k-n3 (n <= 2 proof and checks, reduction R3, the k = 5 CNFs and the k = 6 case-3k
  CNF), k-n3-2 (the k = 6 case-C2 CNF, the multi-cut CEGAR, indep_check.py), kdsm-sibling (encoding E1, CEGAR, E2
  deletion, enum_kdsmi.c, subdivide.py).
- Lenses of run 2026-12-02-1638: kn3-cert (the 64-cube certificate of the k = 6 case-C2 CNF, cadical195 re-verification
  of the other three CNFs, soundness.md, the strict drat-trim log check, the second encoding enc2.py), kn3-proof (R3
  re-derived), tm3-c (n = 2 transfer monoid in C with a Python replay).
- Tools: CaDiCaL 1.9.5 (A. Biere and others) and glucose 4 (G. Audemard, L. Simon) through python-sat (A. Ignatiev,
  A. Morgado, J. Marques-Silva); drat-trim (M. Heule, N. Wetzler, W. Hunt and others).

Note on author_code/subdivide.py: after the first NOVELTY round its docstring was edited to credit Lam and Plaxton
section 3.1 and Lemma 1 (docstring lines only; every code line is unchanged from KDSMI4's copy,
WORKSPACE/runs/2026-12-02-1349/claim/author_code/subdivide.py, which wrote the two lifts).

## Not claimed (PREREG.v2.md section 4, verbatim)
k >= 7; n = 3 for all k (the full form of PREREG.md section 4 stays open; the lens-level result "case 3k closed for
every k" of attempts/tm3-c is not part of this claim); complete lists; anything about 3-DSM-CYC at size 6.

## Files
- objects/: the four certified CNFs (gzip -n), CNF_SHA256.txt (sha256 of each uncompressed CNF), the k = 6 cube list,
  the two lifts and their base instance, the cross-check CNFs (not needed); OBJECTS.md describes each.
- outputs/: saved outputs of the lens runs (drat-trim logs, cube logs, cover check, lift checks, n <= 2 checks);
  outputs/INDEX.md gives the source path of every file.
- author_code/: the programs that wrote the CNFs and ran the checks; author_code/WITHHOLD_IN_PACKAGE.txt.
- PROOFS.md, REPRODUCE.md, SOURCES.md, PUBLICATION_COPIES.txt (files in which the author's workspace path or the
  temporary-folder prefix was replaced, with original sha256), SHA256SUMS.txt.
