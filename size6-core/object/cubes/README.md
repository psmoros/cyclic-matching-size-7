# cubes/: the 6 cube certificates of K6CORE

All paths are relative to claim/. Every file here except README.md, manifest_claim.tsv, cubes_all.tsv and
verdicts/replay_claim_manifest.txt is a
byte-identical copy of an input or output of lens kernel7, run 2026-12-01-2140, except lerner_kernel_fig8.cyc3
(from that run's claim/provenance/). sha256 of every file: claim/SHA256SUMS; author code: code/SOURCES.md.

## Formats
- Skeleton (.skel; also the CYC3 format of .cyc3): '#' starts a comment; first number n; then n lines for men 0..n-1
  (women, best first), n for women (dogs), n for dogs (men); '-' is an empty prefix (no fixed rank). The cube
  skeletons CORE6_*.skel are all-free (every rank open); the class cores enter only through the cube chains.
- Base skeletons (input of code/make_core.py): kernel_only_n6.skel (class K3_01 = Lerner's H, relabelled copy;
  its 9 core lists equal lerner_kernel_fig8.cyc3), k6_K3_00.skel, k6_K3_02.skel: core on agents 0..2 as fixed
  prefixes, agents 3..5 free. make_core6.txt is make_core.py's printed output (allowed and maximal sets).
- Cube file (CORE6_H.jsonl, CORE6_K3_00.jsonl, CORE6_K3_02.jsonl; one JSON object per line): "name"; "nosym": true;
  "S": the maximal allowed set of irrelevant edges [g, i, x] (not read by cert.py); "chains": list of [g, i, [a1,
  a2, ...]] = agent i of gender g (0 men, 1 women, 2 dogs) ranks a1 above a2 above ... (agents of gender g+1).
- Matching list (CORE6_*/CORE6_*.mlist.gz; gzip text): one perfect matching per line "s0 ... s5 | t0 ... t5": man m
  is matched with woman s_m, and woman w with dog t_w; the triples are (m, s_m, t_{s_m}).
- CNF (CORE6_*/CORE6_*.cnf.gz): DIMACS, gzipped; written by code/cert.py; the sha256 below is of the uncompressed CNF.
- Proof (CORE6_*/CORE6_*.drat.gz): DRUP proof in text DRAT format (CaDiCaL 1.9.5 via python-sat), gzipped.

## Per cube
| cube | definition | matchings | CNF (sha256 of uncompressed CNF) | proof |
|---|---|---|---|---|
| CORE6_H_S0 | CORE6_H.skel + CORE6_H.jsonl:CORE6_H_S0 | CORE6_H_S0/CORE6_H_S0.mlist.gz (3004) | CORE6_H_S0/CORE6_H_S0.cnf.gz, 7c07c54da0946d06e34d408b02804451c1a7a3f41053ff696a4f1b0edcbf4124 | not included (21,561,529 bytes gzipped, over 20 MB) |
| CORE6_H_S1 | CORE6_H.skel + CORE6_H.jsonl:CORE6_H_S1 | CORE6_H_S1/CORE6_H_S1.mlist.gz (2540) | CORE6_H_S1/CORE6_H_S1.cnf.gz, 42c8fc8d5ba5d3a956bf0b9c072676a3f354d7a10a28ec60e80a262f85811843 | CORE6_H_S1/CORE6_H_S1.drat.gz |
| CORE6_K3_00_S0 | CORE6_K3_00.skel + CORE6_K3_00.jsonl:CORE6_K3_00_S0 | CORE6_K3_00_S0/CORE6_K3_00_S0.mlist.gz (2644) | CORE6_K3_00_S0/CORE6_K3_00_S0.cnf.gz, d0127f59cfc507ddc981f432a688875ce03d682df0a1a0d0b80eacb1228401ce | not included (43,270,775 bytes gzipped) |
| CORE6_K3_00_S1 | CORE6_K3_00.skel + CORE6_K3_00.jsonl:CORE6_K3_00_S1 | CORE6_K3_00_S1/CORE6_K3_00_S1.mlist.gz (2148) | CORE6_K3_00_S1/CORE6_K3_00_S1.cnf.gz, 577623a55bde4ddc54fc289308d1c4bf99e08ffb8a7ac3f865b8136a674b6a1f | CORE6_K3_00_S1/CORE6_K3_00_S1.drat.gz |
| CORE6_K3_02_S0 | CORE6_K3_02.skel + CORE6_K3_02.jsonl:CORE6_K3_02_S0 | CORE6_K3_02_S0/CORE6_K3_02_S0.mlist.gz (2564) | CORE6_K3_02_S0/CORE6_K3_02_S0.cnf.gz, a541ab569b198150b2dc6b74f44f648667a6975c721bf3b5d98d248e5212f98b | not included (26,600,900 bytes gzipped) |
| CORE6_K3_02_S1 | CORE6_K3_02.skel + CORE6_K3_02.jsonl:CORE6_K3_02_S1 | CORE6_K3_02_S1/CORE6_K3_02_S1.mlist.gz (2508) | CORE6_K3_02_S1/CORE6_K3_02_S1.cnf.gz, facd2454f46541e6a73ff208776ffd24adbc4d1390876185f845d748ac1007f2 | CORE6_K3_02_S1/CORE6_K3_02_S1.drat.gz |

The CNF sha256 values are those of manifest_core6_lens.tsv (kernel7's manifest, paths relative to its lens folder)
and of the CERT lines in verdicts/. cubes_all.tsv lists all 6 cubes with claim-relative paths; manifest_claim.tsv is
the claim-relative manifest for code/replay.py (the 3 cubes whose proofs are included).

## Proofs: sha256 (all 6; the 3 not included can be regenerated)
Saved proofs in runs/2026-12-01-2140/attempts/kernel7/out/cert_core6/ (and in the clone of that lens folder in this
run folder, attempts/kernel7/):

| cube | gzipped bytes | sha256 of .drat.gz | uncompressed bytes | sha256 of the uncompressed proof |
|---|---|---|---|---|
| CORE6_H_S0 | 21561529 | 334612be2466d9af1d3be7b35bf750760b7de98b997d0e2a10f1bf530c7cdb50 | 93214731 | dc8489ae92e2185e09f21930cbfaa894a40a38b1a3ff1a6f10608a30c922cfd5 |
| CORE6_H_S1 | 19043050 | 29da2aa262e3df729c7e06ce2aea39fd7311c71dca31501b59d269ab0e5b8f1f | 80983985 | ff8f0a9f0ba5cda794f82d0a50349a04bb653beea38904160d9bae3619ff804f |
| CORE6_K3_00_S0 | 43270775 | 5d6bb6dbe5c42cd521c8981c14ec23b6508deb4f8ff52447707ac0bd7e338e9e | 169376606 | 5c8f33f4b26d6691600f5a63d42437f6c1020bf51e9fb268cacc60775eafa687 |
| CORE6_K3_00_S1 | 16837710 | e02ac96763c85a2d89434539820c407c75f9e2b98f26247f92270b85aaea07c8 | 72772151 | 99e744fb11a340ffbd1398efeb52612611958dc73d2701efa746d98461beed77 |
| CORE6_K3_02_S0 | 26600900 | 48af2195460bb30ae69a537f015de4d1dfeae4be8ac0e05c4b39366330c81521 | 110726319 | ec0df4461d9604506d45ea14b0141c9b31e5d9738addb21c7b5807cda3f3eada |
| CORE6_K3_02_S1 | 19827585 | da61d30ea01fc8b49ac6bea6126e2ed18c158c2af27cf0d2948e9b5ba9538873 | 87607292 | f0bd9cec08df7ed821ec4b77ed0e6ba3bfc368bfaaefa98cff76e747f7bc0409 |

Regeneration of a proof (REPRODUCE.md step C2): code/cert.py without --nosolve solves the regenerated CNF with
CaDiCaL 1.9.5 (python-sat), writes a new DRUP proof and runs drat-trim on it. A regenerated proof need not be
byte-identical to the saved one (nothing here depends on that); what is checked is that the regenerated CNF has the
sha256 above and that drat-trim verifies a proof for it. Any other DRAT-producing solver may be used instead.

## Verdict lines (verdicts/)
- cert_CORE6_H.txt, cert_CORE6_K3_00.txt, cert_CORE6_K3_02.txt: one CERT line per cube (matchings, vars, clauses,
  cnf_sha256, solver_sat false, drat_trim "s VERIFIED").
- replay_core6.txt: standard-library replay from the saved proofs (all 6 cubes plus the exact-prefix cube K6_all of
  class K3_01, which this claim does not need): "REPLAY_SUMMARY ok=7 bad=0".
- replay_claim_manifest.txt: code/replay.py on manifest_claim.tsv, run from claim/ by the claim builder (the only
  file in verdicts/ not written by lens kernel7): "REPLAY_SUMMARY ok=3 bad=0".
- check2_core6.txt: second encoder (code/check2.py): "sat=False" for all 6 cubes, same clause counts as cert.py.
- test_cert_n4.txt, test_cert_n7.txt: cert.py's cut encoding against a direct blocking scan (inputs in
  encoder_test_inputs/): 0 mismatches.
