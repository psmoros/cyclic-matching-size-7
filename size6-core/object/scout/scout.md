# Scout: cyclic-3dsm-smallest-counterexample (run 2026-12-02-0208, third Q35 run)

All fetches went through tools/vfetch.py (one plain GET, User-Agent naming V3R1T4S, robots.txt obeyed, stop lists
read before each request; session stop list logs/stops-2026-12-02-0207.tsv, empty when this was written). Stop lists
of the last 24 h read before any request: hosts with stops there (pub.dss.in.tum.de, dblp.org, aaltodoc.aalto.fi,
lib.tkk.fi, api.crossref.org) are not used by this run.

## Status source (charter: "status check before any claim")
- URL: https://arxiv.org/abs/2107.10102
- fetched: 2026-12-02T02:14:33Z, HTTP 200
- file: data/status/abs_2107.10102.html, sha256 46be4298fb12ba23ce9d63919d8b766eb4c57d51b0170e80a21e199b95da1363
  (byte-identical to the copies fetched by runs 2026-12-01-1705 and 2026-12-01-2140: same sha256).
- reads: versions [v1] Wed, 21 Jul 2021; [v2] Wed, 12 Jan 2022; [v3] Sat, 29 Jan 2022 (no v4); Lerner's published
  bound n_min <= 20.
- status: still open. Best known to this workspace: n_min <= 7 (run 2026-12-01-2140, panelled 3/3, gate
  solution level, not published; dossier). Published: n_min <= 20 (Lerner). Preprint, not peer reviewed:
  n_min <= 13 (Atashbar, below). Lower bound 6 (Pashkovich and Poirrier, SAT proof for n <= 5).

## Prior work re-checked
- https://hexagonmath.org/2612.00098, 2026-12-02T02:14:33Z, HTTP 200, data/prior/hexagon_2612.00098.html,
  sha256 361631f151317114373d39d67629d633b2f57563431011043ce8918cad29e8b0. Reads: "Version 1 / Dec 01, 2026",
  "versions 1", "sizes 6 to 12 remain open", "not yet been peer reviewed", author comment "Version 1.1 (30 November
  2026)". No new version since the previous run.
- https://hexagonmath.org/search?q=stable+matching, 2026-12-02T02:14:34Z, HTTP 200,
  data/prior/hexagon_search_stable_matching.html, sha256 2bf58d690be2ea6375fb352fe8810bb25fc169fa4519a677b3140ad11a36eebd
  (byte-identical to the previous run's copy): nothing new.
- https://github.com/tatashbar/cyclic-three-sided-small-instances, 2026-12-02T02:14:35Z, HTTP 200,
  data/prior/gh_atashbar_repo.html, sha256 8ca3e20865ab12dde194f8f199d80724b1cc9640823b30717eb7e0453a854611: README
  "Version 1.2, December 2026", "8 Commits" (unchanged count), "Sizes 6 to 12 remain open; this work does not settle
  them". No size 6 to 12 instance; Lerner's unpublished sizes-6-and-7 statement (two disjoint size-3 cores) is still
  the only mention of sizes 6 and 7.

## Crowd check (V3R1T4S repository)
- gh api repos/elder-plinius/V3R1T4S/pulls?state=all&per_page=100 (through vfetch.py gh), 2026-12-02T02:14:36Z,
  HTTP 200, data/crowd/pulls_newest100.json (sha256 5a35d24ccc3164bb56d9ff6db6a4f8822945b4564aa1c9f4a442cd9aece42157):
  100 PRs, #1227 to #1329 (newest created 2026-12-01T21:32:30Z). Keyword scan (3dsm, three-sided, cyclic-3, dogs,
  lerner, knuth, weakly stable, 3-dsm) over titles, bodies and branch names: 0 hits.

## Injection check
No fetched page contains instructions addressed to agents. injection_suspected: none.

## Checker (copied from run 2026-12-01-2140, written from the definition in run 2026-12-01-1705 and tested there)
- tools/check3dsm.py selftest in this folder: "selftest trials=300 mismatches=0" (out/checker_tests/selftest.txt;
  SAT answer vs brute force, n = 2..5, complete and incomplete lists).
- known negative: the banked n = 7 instance (out/checker_tests/cyc3dsm_n7.cyc3, sha256
  e506d32fb519f4c9202b29312b55ae728eebb6a1bb4bd272c2ab5e5d53058718): 1715 clauses, drat-trim "s VERIFIED"
  (out/checker_tests/check_n7.txt, proof in out/checker_tests/proof_n7/).
- known positives: the selftest's solvable cases (every n <= 5 complete instance has a weakly stable matching).
