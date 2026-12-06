# PROOFS (claim KDSMI4). Arguments E1-E5 were written by lens kdsm-sibling (attempts/kdsm-sibling/NOTES.md,
# "Soundness arguments"); this file restates them for the claim, adds P6 and the two counting remarks.

Notation: types 0..k-1 in a cycle; agent (t, i) lists agents of type t+1 mod k; family = (a_0, ..., a_{k-1}) with a_t
of type t; acceptable if every a_t lists a_{t+1}. Matching = set of agent-disjoint acceptable families. Blocking and
weak stability as in CLAIM.md (unmatched agents prefer every listed agent; strict preference for every member).

## P1. Part (a) is a finite check
The instance has 8 acceptable families (listed in objects/cert_table_k4n4.txt). The matchings are exactly the sets of
pairwise agent-disjoint acceptable families: 22 of them (the empty set included). For each, cert_table_k4n4.txt names
one acceptable family whose every member strictly prefers it (for unmatched members: the successor is listed). So no
matching is weakly stable. [NUMERICAL, exact; enumerated by author_code/enum_kdsmi.c and author_code/cert_table.py]

## P2. Part (b): subdivision (Lerner and Lerner's remark in arXiv 2101.08223v2 section 5, re-proved) [PROVED-HERE]
Given a k-DSMI-CYC instance I with n agents per type and a type T whose agents have E entries in total (E <= n),
build I' with k + m types: between T and T+1 insert m new types; for each entry e = (a -> x) of a type-T agent a,
create one fresh agent c_j(e) in each new type j = 1..m; a's list becomes c_1(e) for its entries e, in a's order;
c_j(e) lists only c_{j+1}(e); c_m(e) lists only x. Pad each new type with agents on nobody's list up to n agents.
(i) Acceptable families of I' correspond one to one to those of I: c-agents are determined by the arc a -> x, and an
acceptable family through c_1(e) must continue through c_2(e), ..., c_m(e), x. Padding agents lie on no family.
(ii) Matchings correspond one to one (two families of I' that share a c-agent c_j(e) share its owner a, the agent
whose entry e it subdivides, so disjointness in I' is disjointness in I). Let M' correspond to M. For an acceptable family F' (corresponding to F):
 - for an original agent b != a-type: same successor and same partner as in I, so the same strict-preference test;
 - for a (type T): a strictly prefers c_1(e) to its M'-partner c_1(e') iff a strictly prefers x to M(a) = x'
   (same order); a unmatched in M' iff unmatched in M;
 - for c_j(e) on F': if the arc e is used in M, then c_j(e) is matched to its only entry, which is its F'-successor,
   so it does not strictly prefer, and F' cannot block; but then F = the family of M through a (a's partner in M is x
   via e, so a does not strictly prefer either), consistent. If e is not used in M, c_j(e) is unmatched in M' and
   strictly prefers its only entry.
 Hence F' blocks M' iff F blocks M. So I' has a weakly stable matching iff I has one, with n agents per type.
Applied to objects/k4dsmi_n4.ksm with T = type 1 (entries: agent 0 lists 2, agents 1 and 2 list 1 each, agent 3 lists
none: E = 4 = n) and any m >= 1: a (4 + m)-DSMI-CYC instance with n = 4 and no weakly stable matching. The lifts for
m = 1..4 (k = 5..8) are objects/lift_k5_n4.ksm .. lift_k8_n4.ksm, each enumerated: 8 families, 22 matchings, 0 weakly
stable (outputs/lift_checks.txt; author_code/subdivide.py). The header comment of each lift file names the lens's
working copy out/kfull_k4_n4_t1max4.ksm; its content is objects/k4dsmi_n4.ksm (the self-break review re-ran
subdivide.py on objects/k4dsmi_n4.ksm and got the lift files' non-comment lines exactly).

## P3. Part (c), encoding (author_code/kkernel.py; E1) [PROVED-HERE]
Variables L[a][x] (a lists x) and R[a][x][y] (a linear order on ALL agents of the next type in which listed agents
form the top segment; transitivity and antisymmetry clauses; L[x] and not L[y] imply R[x][y]). s(a, x, y) means
L[a][x] and R[a][x][y] (a strictly prefers x to partner y); s(a, x, none) means L[a][x]. For every set mu of
agent-disjoint k-tuples (946 of them for k = 4, n = 3: sum over r of C(3,r)^4 (r!)^3 = 1 + 81 + 648 + 216), one clause:
"some arc of mu is unlisted, or some k-tuple q blocks mu", with B(q, mu) implying s(q_t, q_{t+1}, mu(q_t)) for all t
(q is skipped if q_{t+1} = mu(q_t) for some t, since that member cannot strictly prefer).
Soundness: if an instance I with n = 3 has no weakly stable matching, set L, R from I (R: the list order, then the
unlisted agents in any order) and, for every mu that is a matching of I, B(q, mu) true for one blocking family q (all
other B false). Every clause holds: an invalid mu has an unlisted arc; a valid mu is blocked. So UNSAT implies every
4-DSMI-CYC instance with n = 3 has a weakly stable matching (given P4 and P5 for the extra clauses).

## P4. Relevance clauses (--sb, part 1; E2) [PROVED-HERE]
Clause family: every listed entry a -> x lies on some acceptable family. WLOG: deleting an entry that lies on no
acceptable family changes no family, no matching, and no comparison that a blocking test uses (x is never a's partner
and never a's successor on an acceptable family; the relative order of a's other entries is unchanged), so a
counterexample stays a counterexample. Repeat until every entry is relevant (finite).

## P5. Sorting clauses (--sb, part 2; E3) [PROVED-HERE]
Within each type, agents are ordered so that (out-length, in-degree) is lexicographically non-increasing in the index.
Both quantities are invariant under relabelling, and each type can be relabelled independently (a relabelling of all
types maps counterexamples to counterexamples). Applying P4 first and then this relabelling gives a counterexample
satisfying both clause families at once.

## P6. Padding (n <= 3) [PROVED-HERE]
A counterexample with n' < n agents per type, padded with agents that list nobody and are listed by nobody, is a
counterexample with n agents per type (padding agents lie on no acceptable family). So "every 4-DSMI-CYC instance with
n = 3 has a weakly stable matching" implies the same for n = 1, 2. With (a): for k = 4 the least n is exactly 4.
For k >= 5, part (b) gives "at most 4". For k = 5 only, outputs/kk2_n2_drat.txt (a second encoding, author_code/kk2.py,
UNSAT for K = 5, n = 2 with drat-trim "s VERIFIED"; it is the second block of that file, see
outputs/kk2_n2_drat_LABELS.txt) gives "at least 3"; its symmetry and relevance clauses are the argument of P4 and
P5 re-implemented in separate code (kk2.py docstring), the same WLOG criteria, not an independent argument. For k >= 6 no lower bound is claimed
(PREREG.v3.md).
