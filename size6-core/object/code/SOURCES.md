# code/ and checker/: sources (every file byte-identical to its source; sha256 of the file)

Paths are relative to the workspace root WORKSPACE. Authors: lens kernel7 and lens census3-cert of run 2026-12-01-2140
(cegar.py and skel.py are earlier code of run 2026-12-01-1705, lenses completion-cegar and push7-cegar, reused unedited
by kernel7 for its second encoder). checker/drat-trim.c is the third-party DRAT proof checker drat-trim (M. Heule et
al.), the workspace's copy.

| file (in claim/) | source | sha256 |
|---|---|---|
| checker/drat-trim.c | WORKSPACE/runs/2026-12-02-0208/tools/drat-trim.c | d834b649f437e091597f5347f259b9f681087f89ca0844d0cee250a1a1a0c2ee |
| code/burnside.c | WORKSPACE/runs/2026-12-01-2140/attempts/census3-cert/code/burnside.c | 44e4a54a2ab8b621e29af0f32c36a4da35aa5f9effb3601d16ddb044044d3a30 |
| code/cegar.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/cegar.py | 7943a0ba6b2aa89c130a4f6af5afe71d4f7c4a40b80745a2a1d79ef6d85452d7 |
| code/census3x.c | WORKSPACE/runs/2026-12-01-2140/attempts/census3-cert/code/census3x.c | 34ab355583ebe1932eca709266df122372c0f21db6ff2514444262915da8d64c |
| code/cert.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/cert.py | 9958f129932df6e89b371f82aef0a0aee502e184c14abb73ada24ef42f312e00 |
| code/check2.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/check2.py | 71932f80ab4706fef7c974d5c02933b43d24bc6da3d22436c39ba5fa8a9fb80a |
| code/make_core.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/make_core.py | 15ee8e9a907897c93537369ac14099aea51887033a6184c64e1d699dd0bc261c |
| code/make_corebij.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/make_corebij.py | faffe59eb62381e5ad3620325448b53c74315680876f9f8172dc317c00d83fe3 |
| code/rechk.py | WORKSPACE/runs/2026-12-01-2140/attempts/census3-cert/code/rechk.py | e68315b78c5ca0797491031ec4fb1f67c1be0d290d35ef99b51b8b8f820f5e9a |
| code/replay.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/replay.py | 55710a7b121acd3c80b0bcf069b1a434dbb305e66c1b65884f1716bca969c30f |
| code/satcensus.py | WORKSPACE/runs/2026-12-01-2140/attempts/census3-cert/code/satcensus.py | e054e44cd62e789d1e8f5d937c8a92d3ee81233782477762014a0ee2fcee46cb |
| code/skel.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/skel.py | b4c2785ba90a0e039e5d0d799a7ff44765234177a8dadd802802dc1e7dbf9bfa |
| code/test_cert.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/test_cert.py | ef0035bf8cf72a833eb5da3b2b753dc1193132e09b44c4894ba8eb4607729239 |
| code/test_core_cover.py | WORKSPACE/runs/2026-12-01-2140/attempts/kernel7/code/test_core_cover.py | eb4b3f33a26fbf4c1a10f88d18d1ce89474c2687c5823aa72ec82db0b75e46b0 |

What each file is (as its author wrote it; see each file's docstring):
- code/cert.py: certificate builder for one cube (own skeleton parser, own numbering, own cut encoding; shares no code
  with the CEGAR code that produced the matching lists). With --nosolve it is standard library only and writes the CNF
  and prints its sha256; without --nosolve it solves with CaDiCaL 1.9.5 (python-sat), writes a DRUP proof and runs
  drat-trim on it.
- code/replay.py: standard-library replay: for each manifest line, regenerate the CNF with cert.py --nosolve, compare
  its sha256, gunzip the saved proof and run drat-trim. It takes the folder above its own code/ folder as the root of
  the manifest paths, so code/replay.py run on cubes/manifest_claim.tsv uses claim/ as root.
- code/make_core.py: computes the allowed and maximal irrelevant-edge sets for one class and writes the cube file
  (output for the three classes: cubes/make_core6.txt; cube files cubes/CORE6_*.jsonl). make_corebij.py is the n = 7
  variant (not used by this claim; included because it shares the cube construction).
- code/check2.py (+ cegar.py, skel.py): second encoder (another lens's outer encoding), solves each cube CNF once.
- code/test_core_cover.py: randomized cover self-test (positive and negative controls).
- code/test_cert.py: test of cert.py's cut encoding against a direct blocking scan.
- code/census3x.c: exhaustive C census of reduced size-3 instances (all 2^27 edge sets).
- code/satcensus.py: SAT census, one CNF per entry count, drat-trim on every final UNSAT.
- code/rechk.py: standard-library re-checker of the census artefacts (modes reps, randtest, certs).
- code/burnside.c: independent orbit count (orbit-counting lemma).

Hard-coded paths (the files are byte-identical, so these were not edited):
- cert.py and replay.py call drat-trim at the absolute path WORKSPACE/runs/2026-12-01-2140/tools/drat-trim, written
  out in full in the file. That file exists on this machine. cert.py --nosolve never calls it.
- satcensus.py and rechk.py (mode certs) call drat-trim at code/../../../tools/drat-trim relative to their own
  location; REPRODUCE.md builds a scratch layout in which that path exists.
