# Coverage argument for K6CORE (PREREG.md section 3, items 2 and 3)

Notation. Genders are numbered 0 = men, 1 = women, 2 = dogs; an agent of gender g lists agents of gender g+1 (mod 3).
An edge (g, i, x) means "agent i of gender g lists agent x of gender g+1". Definitions 1 to 5 of CLAIM.md are used
throughout. Agents 0, 1, 2 of each gender are the core agents after relabelling; agents 3, 4, 5 are the free agents.

## Step 1. The reduced part of a core is a copy of one of 3 classes
Let I be a complete size-6 instance with a size-3 core, J the incomplete instance of its prefixes (CLAIM.md,
definition 4). Let J_red be J with every list entry removed that lies in no family of J.
- Removing an edge that lies in no family removes no family and creates none, so J and J_red have the same families.
- Each agent's order on the entries that remain is the order of I, so for every agent the order among its partners
  in families is the same in J and J_red. Matchings (sets of disjoint families), singleness and the blocking rule of
  definition 3 depend only on the families and on these orders. Hence J_red has a weakly stable matching iff J has
  one: J_red has none.
- Every entry of J_red lies in a family of J = a family of J_red, so J_red is reduced.
By the census (census/; PREREG.md 3.1), every reduced size-3 instance without a weakly stable matching (empty lists and
unused agents allowed) is a G-image of exactly one of K3_00, K3_01, K3_02, and each class has a trivial automorphism
group (census/out/census3x.txt: "classes 3", "aut 1", "labelled_copies 648", 1944 labelled instances in all). So
there is an element of G (a gender rotation and relabellings within genders) mapping J_red onto a class
representative X.

Apply that element to the whole instance I (rotating I's genders and relabelling its agents so that the core agents
become agents 0, 1, 2 of each gender and J_red becomes exactly X; the free agents receive the labels 3, 4, 5 in any
order). Relabelling and gender rotation map complete instances to complete instances, cores to cores, and weakly
stable matchings to weakly stable matchings, so it is enough to show that the relabelled instance has a weakly stable
matching. From now on I is the relabelled instance.

The cube files use for class K3_01 the relabelled copy written as the core of cubes/kernel_only_n6.skel (agents 0..2
of each gender; m0: w0 w2; m1: w1 w0; m2: w1 / w0: d0 d1; w1: d1 d2 d0; w2: d2 / d0: m1; d1: m0 m1; d2: m0 m2). These
nine lists are exactly those of cubes/lerner_kernel_fig8.cyc3, whose canonical code under G is 000118e04bd81389, the
code of K3_01 (census/out/canon_literature.txt). For K3_00 and K3_02 the cores of cubes/k6_K3_00.skel and
cubes/k6_K3_02.skel are the representatives census/result/K3_00.cyc3 and K3_02.cyc3 themselves. Any representative
of a class serves, because the choice of group element in the previous paragraph is free.

## Step 2. What the core forces on the core agents' lists
For a core agent a write X(a) for its list in X (a subsequence of its prefix J(a), in the same order) and l(a) for
the last entry of X(a). l(a) exists because every list of every class is non-empty (census/out/rep_stats.txt: list
lengths 2, 2, 1, 3, 2, 1, 2, 2, 1; census/out/rechk_reps.txt: "nonempty_lists 9").
J(a) is a prefix of a's complete list in I and contains l(a), so every agent that a ranks above l(a) is in J(a), hence
a core agent. Therefore in I:
- (i) the entries of X(a) appear in a's list in the order of X(a);
- (ii) every free agent (3, 4, 5) is ranked below l(a);
- (iii) a core agent x of the next gender that is not in X(a) and is ranked above l(a) lies in J(a) minus J_red(a):
  the edge (a, x) is an edge of J that lies in no family of J.
Entries of J(a) after l(a) are core agents ranked below l(a); they impose nothing further, so the prefix can be cut
back to end at l(a) without changing anything used below.

## Step 3. Irrelevant-edge sets
Let S be the set of edges (a, x) of type (iii). The edges of X together with S are edges of J, so every family of
X + S is a family of J; since no edge of S lies in a family of J, no edge of S lies in a family of X + S. Call a set S
of non-list core edges (edges (g, i, x) with i, x core agents and x not in X(i)) **allowed** if no edge of S lies in
a family of X + S. Subsets of allowed sets are allowed (fewer edges, fewer families), so every allowed set lies in a
maximal one.

code/make_core.py enumerates all subsets of the 11 non-list core edges of each class (2^11 = 2048 subsets) and prints
(cubes/make_core6.txt), for each class: "allowed sets: 6", with exactly 2 maximal sets:
- class K3_01 (cube family CORE6_H): {(0,1,2), (0,2,0)} and {(0,2,0), (1,2,0)}; irrelevant single edges (0,1,2),
  (0,2,0), (1,2,0);
- class K3_00 (CORE6_K3_00): {(0,0,2), (0,2,1)} and {(0,2,1), (1,2,2)};
- class K3_02 (CORE6_K3_02): {(0,0,2), (0,2,1)} and {(0,2,1), (1,2,2)}.
(Only the 3 single irrelevant edges can occur in an allowed set, so the 6 allowed sets are the empty set, the 3
singletons and the 2 maximal pairs.)

## Step 4. The cube family
For class X and a maximal allowed set S_max, Cube(X, S_max) is the set of complete size-6 instances in which, for
every core agent a:
- (c1) X(a) appears in order (for |X(a)| >= 2);
- (c2) l(a) is ranked above each free agent 3, 4, 5;
- (c3) for every non-list core edge (a, x) NOT in S_max: l(a) is ranked above x;
plus the three symmetry sorts of step 5. Nothing else is constrained: free agents' lists are arbitrary, and so is
everything below l(a) and the position of the S_max edges.
In the cube files (cubes/CORE6_*.jsonl) each constraint is a chain [g, i, [a1, a2, ...]] meaning "agent i of gender
g ranks a1 above a2 above ..."; "nosym": true tells code/cert.py not to add its own symmetry break, because the cube
carries it as its last three chains [2, 0, [3, 4, 5]], [0, 0, [3, 4, 5]], [1, 0, [3, 4, 5]]. The field "S" records
S_max and is not read by cert.py. The 6 cubes are CORE6_H_S0, CORE6_H_S1, CORE6_K3_00_S0, CORE6_K3_00_S1,
CORE6_K3_02_S0 and CORE6_K3_02_S1 (each has 45 chains).

**Why the union of the 6 cubes contains every instance of the population.** After step 1, I has the core on agents
0..2 with J_red = X for one of the 3 classes. By steps 2 and 3, (c1) and (c2) hold, and the set S of type-(iii) edges
is allowed, so S is contained in a maximal allowed set S_max. For a non-list core edge (a, x) not in S_max, (a, x) is
not in S either, so x is not ranked above l(a); since x is not in X(a), x is not l(a); so x is ranked below l(a),
which is (c3). Hence I lies in Cube(X, S_max) except possibly for the symmetry sorts, which step 5 supplies after a
relabelling of the free agents. The case S = empty (no irrelevant edge above any list end) lies in both cubes of its
class.

## Step 5. Symmetry break among the non-core agents
Constraints (c1) to (c3) mention free agents only through (c2), which is symmetric in 3, 4, 5. So permuting the free
agents of one gender h (relabelling them) maps an instance of Cube(X, S_max) to an instance of the same cube, keeps
the core and J_red = X, and preserves the existence of a weakly stable matching.
Choose the permutation of the free agents of gender h so that core agent 0 of gender h-1 ranks them 3 above 4 above 5
(relabel them by their order in that agent's list). This permutation changes only (a) which free agent of gender h owns
which list and (b) the entries that refer to gender-h agents, which sit in the lists of gender h-1. The sort for
gender h+1 sits on core agent 0 of gender h, whose own list (over gender h+1) is unchanged; the sort for gender h-1
sits on core agent 0 of gender h+1, whose list is over gender h+2 = h-1 and is also unchanged. So the three sorts
(on dog 0 for free men, on man 0 for free women, on woman 0 for free dogs) can be applied one after another, and
every orbit of the population under these relabellings meets the sorted part of a cube.

## Step 6. Every cube is closed, and every cut is sound
For each cube, the CNF in cubes/CORE6_*/CORE6_*.cnf.gz was regenerated by code/cert.py (separately written: own
skeleton parser, own numbering, own cut encoding; no code shared with the CEGAR code that collected the matchings)
from the all-free skeleton cubes/CORE6_*.skel, the cube and the matching list. Its clauses are:
- one variable per agent and unordered pair of agents of the next gender ("i strictly prefers a to b"), with the two
  clauses excluding a 3-cycle on every triple of agents, so that the models are exactly the strict total orders of
  all 18 lists;
- the cube's chains as unit clauses;
- for every listed matching mu (a perfect matching; cert.py rejects any line that is not a pair of permutations), one
  clause saying "some triple (m, w, d) blocks mu": the disjunction over all triples of [m prefers w to his woman in
  mu] and [w prefers d to her dog in mu] and [d prefers m to its man in mu], with one auxiliary variable per distinct
  conjunction (auxiliary implies each conjunct).
**Soundness of every cut.** An instance without a weakly stable matching has every perfect matching blocked, so it
satisfies every such clause (set each auxiliary to the truth value of its conjunction). Hence if the CNF is
unsatisfiable, no instance in the (sorted) cube lacks a weakly stable matching: each of them has one of the listed
matchings weakly stable. No other kind of cut is used.

All 6 CNFs are UNSAT with a DRAT proof that drat-trim reports as "s VERIFIED" (cubes/verdicts/cert_CORE6_H.txt,
cert_CORE6_K3_00.txt, cert_CORE6_K3_02.txt; replay from the saved proofs cubes/verdicts/replay_core6.txt:
"REPLAY_SUMMARY ok=7 bad=0", which also covers the exact-prefix cube K6_all not needed here). A second encoder (the
outer encoding of another lens, code/check2.py with code/cegar.py) gives UNSAT on all 6 with the same clause counts
(cubes/verdicts/check2_core6.txt: "CHECK2 CORE6_H_S0 matchings=3004 outer_clauses=73475 sat=False", and so on).
cert.py's cut encoding was tested against a direct blocking scan (cubes/verdicts/test_cert_n4.txt: "completions=30
matchings_checked=17280 blocked=15130 mismatches=0"; test_cert_n7.txt: "matchings_checked=1000 mismatches=0").

Per cube (cubes/verdicts/cert_CORE6_*.txt):

| cube | listed matchings | vars | clauses | CNF sha256 | drat-trim |
|---|---|---|---|---|---|
| CORE6_H_S0 | 3004 | 23504 | 73475 | 7c07c54da0946d06e34d408b02804451c1a7a3f41053ff696a4f1b0edcbf4124 | s VERIFIED |
| CORE6_H_S1 | 2540 | 22444 | 69831 | 42c8fc8d5ba5d3a956bf0b9c072676a3f354d7a10a28ec60e80a262f85811843 | s VERIFIED |
| CORE6_K3_00_S0 | 2644 | 22901 | 71306 | d0127f59cfc507ddc981f432a688875ce03d682df0a1a0d0b80eacb1228401ce | s VERIFIED |
| CORE6_K3_00_S1 | 2148 | 22133 | 68506 | 577623a55bde4ddc54fc289308d1c4bf99e08ffb8a7ac3f865b8136a674b6a1f | s VERIFIED |
| CORE6_K3_02_S0 | 2564 | 23335 | 72528 | a541ab569b198150b2dc6b74f44f648667a6975c721bf3b5d98d248e5212f98b | s VERIFIED |
| CORE6_K3_02_S1 | 2508 | 22992 | 71443 | facd2454f46541e6a73ff208776ffd24adbc4d1390876185f845d748ac1007f2 | s VERIFIED |

## Step 7. Conclusion
Every complete size-6 instance with a size-3 core is, after a gender rotation and relabelling (step 1) and a
relabelling of free agents (step 5), an instance of one of the 6 sorted cubes (step 4); each cube's CNF is UNSAT
with a verified proof and only sound cuts (step 6); so the instance has a weakly stable matching (one of its cube's
listed matchings). This uses the census (exactly 3 classes) and the six certificates; it is computer-assisted.

## Randomized cover self-test (positive and negative controls)
code/test_core_cover.py draws, per class, random complete instances that contain the core in the sense of the claim
(X-lists in order as the top structure, a random allowed set S of non-list core edges inserted at random positions
above the last X-list entry or left below, everything else in random order below), applies the symmetry sort, and
checks membership in at least one cube; the negative control inserts a RELEVANT non-list edge above the last X-list
entry, which must fail every cube. Saved output, coverage_tests/test_core_cover.txt:
- "TEST_CORE_COVER skel/kernel_only_n6.skel allowed_sets=6 relevant_nonlist=8 positives_covered=2000/2000
  negatives_rejected=2000/2000" (class K3_01, cubes CORE6_H);
- the same line for skel/k6_K3_00.skel and skel/k6_K3_02.skel: 2000/2000 and 2000/2000 each;
- a fourth line for the size-7 skeleton (kernel_only_n7.skel), not used by this claim.
The same three commands with seed 1, run from claim/ by the claim builder (REPRODUCE.md step E), give the same
counts: coverage_tests/test_core_cover_seed1.txt.
Scope of this test: it generates instances under the known labelling (core on agents 0..2, J_red = X), so it checks
the cube encoding of conditions (c1) to (c3) and the sort, not step 1 (finding the core and the group element). The
coverage itself rests on the written argument above.
