# SOURCES (claim KDSMI56)

The claim assembler made no web request. Every source below was opened from a local copy (path and sha256 given);
the web fetch records are those of the run's scout (data/ of run 2026-12-02-1638, scout.md) and of earlier runs.

## Published sources opened
- arXiv abstract page https://arxiv.org/abs/2101.08223 (E. Yu. Lerner and R. E. Lerner, "Minimal instances with no
  weakly stable matching for three-sided problem with cyclic incomplete preferences"): fetched by the run's scout at
  2026-12-02T16:42:14Z, HTTP 200, saved as data/arxiv_2101.08223_abs.html of run 2026-12-02-1638 (byte copy in the claim
  run folder 2026-12-02-1817, data/), sha256 49d572515eee7406c0b5e305c7034b3dacb27088629c34bcd47a259f87c25cdb
  (byte-identical to the copy of KDSMI4's NOVELTY skeptic). Read here: title; submission history v1 (20 Jan 2021) and
  v2 (21 Jul 2021), no later version. Supports: the status of the question (no newer version on arXiv).
- PDF of arXiv 2101.08223v2 saved by run 2026-12-01-1705 (WORKSPACE/runs/2026-12-01-1705/data/arxiv/lerner_lerner_2101.08223.pdf,
  sha256 f7e5020471821174650b9ffe3c8cecf8e98e77a789e7b9fe08eb142c8c31f76d; first line of its text "arXiv:2101.08223v2
  [math.CO] 21 Jul 2021"). Text read through pdftotext into a pipe (no text file kept). Supports: the open-question
  quote of CLAIM.md (final section, "The question about the existence of such counterexamples for n = 3 and n = 4
  still remains open."); the k = 3 top-family argument credited in PROOFS.md S2 (section 4: "if the family (v0, v1, v2)
  enters in a matching, then these vertices can enter in no blocking triple. But then we again get the case of n = 2
  which is mentioned in the statement of Theorem 1"); Theorem 1 (n <= 2 solvable at k = 3) credited in PROOFS.md N2.

## Cited, not opened by the assembler
- C.-K. Lam and C. G. Plaxton, "On the existence of three-dimensional stable matchings with cyclic preferences", Theory
  of Computing Systems (2022), section 2.1: the model. The model text of CLAIM.md is quoted from BRIEF.md section 1(b)
  of run 2026-12-02-1638 (KDSMI4's PREREG.v2 wording); KDSMI4's NOVELTY skeptic read the manuscript
  (https://www.cs.utexas.edu/~plaxton/pubs/2022/tocs_cyclic.pdf, fetched 2026-12-02T14:44:12Z, HTTP 200, as recorded in
  KDSMI4's package README).
- Eriksson, Sjostrand and Strimling (2006) and Pashkovich and Poirrier (2020): the complete-list (3-DSM-CYC) form of the
  top-family argument, credited in PROOFS.md S2 as found by earlier V3R1T4S NOVELTY panels; not re-read here.
- KDSMI4 (V3R1T4S lead result): WORKSPACE/runs/2026-12-02-1349/claim (CLAIM.md, PROOFS.md P2, objects/lift_k5_n4.ksm,
  lift_k6_n4.ksm, k4dsmi_n4.ksm, outputs/lift_checks.txt, author_code/subdivide.py, enum_kdsmi.c), read and copied.

## Internal sources (lens folders) read and copied; outputs/INDEX.md gives the source of every copied file
- WORKSPACE/runs/2026-12-02-1149/attempts/k-n3: proof_n2.md (N2), report.md (R3, k = 5 and k = 6 case-3k CNFs),
  code/, out/, result/.
- WORKSPACE/runs/2026-12-02-1149/attempts/k-n3-2: report.md, result/k6n3_c2/REPRODUCE.md, out/ (the k = 6 case-C2 CNF).
- WORKSPACE/runs/2026-12-02-1638/attempts/kn3-cert: report.md, soundness.md (S1-S4, E1, cube cover), result/REPRODUCE.md,
  code/, result/ (CNFs, drat-trim logs, cube logs, cover checks).
- WORKSPACE/runs/2026-12-02-1638/attempts/kn3-proof: report.md and proof_n3.md section 2 (R3 re-derived).
- WORKSPACE/runs/2026-12-02-1638/attempts/tm3-c: report.md, result/REPRODUCE.md, result/n2_allk/, code/tmc.c, code/replay.py.
- Run 2026-12-02-1638: PREREG.md, PREREG.v2.md, BRIEF.md, scout.md, LENS_RULES.md (byte copies in the claim run folder).

## Tools
- drat-trim (M. Heule, N. Wetzler, W. Hunt and others; MIT licence): WORKSPACE/runs/2026-12-02-1817/tools/drat-trim
  (sha256 eaa80479b8af9b9338688e37c10347fc26a76e3722858a3637c47ea6f38ec8f5, the same binary as the run's tools/drat-trim
  that checked every log), source drat-trim.c next to it (sha256 d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee).
- python-sat 1.9.dev25 in WORKSPACE/venvs/sat313 (solvers cadical195 = CaDiCaL 1.9.5, glucose4).

## Added after the first NOVELTY round (text-only credit repairs)
- Lerner and Lerner, arXiv 2101.08223v2 PDF (same local copy, sha256 f7e50204...), re-read through pdftotext by the main
  session: Lemma 1; the "basic subgraph" (edges of rank 1) and its cycles of length 3 or 6 in the proof of Theorem 1;
  section 4: "the basic subgraph of the graph G represents either a cycle of length 9, or a cycle of length 6 with three
  edges that lead to this cycle" and "For the first basic graph shown in Fig. 1 (a cycle formed by 9 vertices), no such
  graph for problem 3SDMI with no stable matching was obtained"; section 5: "some development of ideas proposed in the
  paper [6]" ([6] = Lam and Plaxton); introduction: "In [2], one proves that with complete preference lists a stable
  matching always exists, provided that n <= k" ([2] = E. Boros, V. Gurvich, S. Jaslar, D. Krasner, Stable matchings in
  three-sided systems with cyclic preferences, Discrete Math. 289(1-3) (2004) 1-10). Supports the credits of CLAIM.md.
- Lam and Plaxton, section 3.1 and Lemma 1 (subdivision by chains of single-entry dummy agents; one-to-one
  correspondence of families, matchings and blocking families): read by the first NOVELTY skeptic in the manuscript
  text saved by run 2026-12-02-1349's panel; cited here, not re-opened by the main session.
- Boros, Gurvich, Jaslar and Krasner 2004: known here only through Lerner and Lerner's introduction (not opened).

## Added after the second NOVELTY round (text-only credit repairs)
- Pashkovich and Poirrier, arXiv 1807.05638v2: text saved by run 2026-12-02-0849's NOVELTY skeptic
  (runs/2026-12-02-0849/panel_work/novelty/pp_1807.05638.txt.gz), re-read by the main session at 20:28Z. Section 2:
  "we formulate a satisfiability problem such that there exists an instance of (c3DSM) with no stable matching if and
  only if the constructed formula is satisfiable"; "we use only one of the variables {x_{a,b,b'}, x_{a,b',b}} as an
  explicit variable while the other is implicitly defined as its negation"; "B(M) := {(a, b, c) in A x B x C : b !=
  M(a), c != M(b), a != M(c)}"; "Each variable z_{M,a,b,c} can be True only if the triple (a, b, c) is blocking for the
  matching M"; "F := F_ord AND F_z AND F_stab". Remark 5 (top-family argument), "which already appeared in [6]".
  Supports the E1 credit in CLAIM.md and the PROOFS.md E1 heading.
- Eriksson, Sjostrand and Strimling, arXiv math/0411028: text saved by run 2026-12-02-0849's NOVELTY skeptic
  (ess_math0411028.txt.gz in the same folder); section 7.3: "We remove the triple a1 b1 c1 for a while."
- Lam and Plaxton, manuscript text saved by run 2026-12-02-1349's NOVELTY skeptic
  (runs/2026-12-02-1349/panel_work/novelty/dl_lp/tocs_cyclic.txt.gz), introduction: "Hofbauer [10] showed that for
  k >= 3, every k-DSM-CYC instance with at most k + 1 agents per type has a weakly stable matching"; "3-DSMI-CYC,
  Biro and McDermid [2] showed that determining whether a weakly stable matching exists is NP-complete".
  Hofbauer, Biro-McDermid and Gale-Shapley were not opened; they are cited through these texts or as standard.
