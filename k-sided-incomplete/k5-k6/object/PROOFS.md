# PROOFS (claim KDSMI56)

Sources of the arguments, credited: N2 is the hand proof of lens k-n3 of run 2026-12-02-1149 (its proof_n2.md, steps
1-3 with F1-F6), restated; S1-S4 and E1 are lens kn3-cert's soundness.md (run 2026-12-02-1638, sections 1-3, 6, 9),
restated, with R3 as first written by lens k-n3 (run 2026-12-02-1149, report R3) and re-derived by lens kn3-proof (run
2026-12-02-1638, proof_n3.md section 2); LIFT is KDSMI4's P2 (runs/2026-12-02-1349/claim/PROOFS.md), restated.
Labels: PROVED-HERE (a complete argument written below), NUMERICAL (a program output; exhaustive only where said),
KNOWN (published or a trusted tool).

## 0. Notation
Types t in Z_k; agents (t, i), i in {0, ..., n-1}. Agent (t, i) has a strict list over a subset of type t+1. A family
q = (q_0, ..., q_{k-1}) (q_t an agent index of type t) is acceptable if (t, q_t) lists (t+1, q_{t+1}) for every t
(indices of types mod k). A matching M is a set of agent-disjoint acceptable families; M(a) is the successor of a in
its family of M (undefined if a is unmatched). q blocks M if q is acceptable and every member a = (t, q_t) is unmatched
in M or ranks q_{t+1} strictly above M(a) (an unmatched agent strictly prefers every listed agent). M is weakly stable
if no family blocks it. A counterexample is an instance with no weakly stable matching; "solvable" means not a
counterexample. The top choice tau(a) of an agent with a nonempty list is the first entry of its list.

## PAD. Padding [PROVED-HERE]
An agent that lists nobody and is listed by nobody lies on no acceptable family, so adding such agents to an instance
changes no acceptable family, no matching and no blocking test. So an instance with n' < n agents in some types, padded
to n agents per type in this way, has exactly the same weakly stable matchings. Hence "every instance with exactly n
agents per type (empty-list agents allowed) is solvable" implies the same for every instance with at most n agents per
type. Used with n = 2 (inside N2) and with n = 3 (part (a)).

## N2. Every k-DSMI-CYC instance with n <= 2 has a weakly stable matching, every k >= 2 [PROVED-HERE; lens k-n3]
For k = 3 this is Lerner and Lerner's Theorem 1 (KNOWN). The structure of the proof below follows theirs: their proof
splits the cycles of the rank-1 "basic subgraph" into lengths 3 and 6, as N2 splits the top-choice map into a k-cycle
(a top family) and a 2k-cycle, and at k = 3 the family E of step F6 is their family (v0, v4, v2). By PAD it suffices to treat n = 1 and n = 2 exactly.

N2.0 (n = 1). The only possible family is ((0,0), ..., (k-1,0)). If it is acceptable, take it: every agent is with its
only listed agent, so nobody strictly prefers anything. Otherwise take the empty matching: no acceptable family exists,
so none blocks. Now n = 2.

N2.1 (an empty list). Suppose agent u of type t has an empty list. Then u is on no acceptable family, so every
acceptable family passes through v, the other agent of type t. If there is no acceptable family, the empty matching is
weakly stable. Otherwise let f be an acceptable family in which v's successor is v's most preferred agent among all
successors of v on acceptable families, and M = {f}. A blocking family q is acceptable, so q_t = v and q_{t+1} is a
successor of v on an acceptable family; v would have to rank q_{t+1} strictly above f_{t+1}: impossible. M is weakly
stable.

N2.2 (a top family). Now every list is nonempty, so tau is total. Its functional graph has a cycle; tau moves from type
t to type t+1, so every cycle has length k or 2k. If there is a k-cycle T = (T_0, ..., T_{k-1}), T is an acceptable
family in which every member is with its top choice (a "top family"). Let T' be the family of the other agents;
M = {T, T'} if T' is acceptable, else M = {T}. A blocking family meeting T at T_t would need T_t to strictly prefer
something to its top choice: impossible. So a blocking family avoids T, i.e. it is T'; if T' is acceptable it is in M
(and an agent never strictly prefers its own partner), otherwise it is not acceptable and cannot block. M is weakly
stable.

N2.3 (tau is one 2k-cycle). Otherwise tau is a single cycle a_0 -> a_1 -> ... -> a_{2k-1} -> a_0 through all 2k agents
(indices mod 2k): a_i has type i mod k, the other agent of that type is a_{i+k}, and every list is either [a_{i+1}] or
[a_{i+1}, a_{i+k+1}]. Call a_i flexible if its list has length 2, and let I = {i : a_i flexible} (a subset of Z_{2k}).
- (F1) For i in I let g(i) = {a_i, a_{i+k+1}, a_{i+k+2}, ..., a_{i+2k-1}} (one agent per type). It is an acceptable
  family: a_i -> a_{i+k+1} is a_i's second entry, every other arc is a top arc, and tau(a_{i+2k-1}) = a_i closes it. In
  g(i) every member except a_i is with its top choice; a_i is with its second choice.
- (F2) Blockers of {g(i)}. Members of g(i) other than a_i never strictly prefer anything to their partner, so a blocking
  family q contains no member of g(i) except possibly a_i, and if it contains a_i then q's successor of a_i is a_i's top
  a_{i+1}. The agents outside g(i) are a_{i+k} (type i) and a_{i+1}, ..., a_{i+k-1}. Hence q is one of
  q1 = (a_{i+k}, a_{i+1}, ..., a_{i+k-1}) = g(i+k): acceptable iff a_{i+k} -> a_{i+1} is listed, i.e. iff i+k is in I;
  all its members are unmatched in {g(i)}, so it blocks iff i+k is in I;
  q2 = (a_i, a_{i+1}, ..., a_{i+k-1}) = g(i+k-1): acceptable iff a_{i+k-1} -> a_i is listed (its top is a_{i+k}), i.e.
  iff i+k-1 is in I; a_i strictly prefers a_{i+1} to its partner a_{i+k+1}, the others are unmatched, so it blocks iff
  i+k-1 is in I. So {g(i)} is weakly stable iff i+k and i+k-1 are both outside I.
- (F3) If i and i+k are both in I, M = {g(i), g(i+k)} is a perfect matching (g(i+k) = q1 consists of the agents
  outside g(i)). Every agent is matched, so every member of a blocking family must be with its second choice in M; only
  a_i and a_{i+k} are, and they have the same type, while a family has k >= 2 members of distinct types. M is weakly
  stable.
- (F4) If I is empty, no family is acceptable (an acceptable family would use only top arcs, i.e. be a k-cycle of tau);
  the empty matching is weakly stable.
- (F5) Otherwise, if no i in I has i+k in I (else F3) and no i in I has i+k-1 outside I (else F2 gives a weakly stable
  {g(i)}), then I is closed under adding k-1 in Z_{2k} and meets none of its translates by k. gcd(k-1, 2k) =
  gcd(k-1, 2): if k is even, the orbit of any i under +(k-1) is all of Z_{2k}, so I = Z_{2k}, contradicting "i+k not in
  I". So k is odd, I contains a whole parity class C of Z_{2k} and nothing of C + k (the other class): I = C. Since k is
  odd, a_t and a_{t+k} have opposite parity, so each type t has exactly one flexible agent e_t; tau maps flexible agents
  to non-flexible ones and non-flexible ones to flexible ones (it adds 1 to the index).
- (F6) In that case E = (e_0, ..., e_{k-1}) is acceptable (a flexible agent lists both agents of the next type). Let q
  block {E}. If q_t = e_t, e_t must strictly prefer q_{t+1} to e_{t+1}; e_t's top tau(e_t) is non-flexible, so e_{t+1}
  is its second entry and q_{t+1} = tau(e_t), the non-flexible agent of type t+1. If q_t is the non-flexible agent of
  type t, its list is [tau(q_t)] and tau(q_t) is flexible, so q_{t+1} = e_{t+1}. So q switches between E and its
  complement at every step and, k being odd, q_k = q_0 is impossible. {E} is weakly stable.
N2.1-N2.3 cover every instance with n = 2. QED.

Checks of N2 (saved outputs, not the basis of the proof):
- NUMERICAL, exhaustive: author_code/proof_n2_check.py builds, for EVERY n = 2 instance (25^k of them), the matching
  the proof prescribes and verifies it by a direct blocking scan: "prescribed_matching_blocked=0" for K = 2 (625
  instances), 3 (15625), 4 (390625), 5 (9765625) (outputs/n_le_2/proof_n2_check_k2.log ... _k5.log). author_code/bf.py,
  a separate brute force: no_weakly_stable=0 for k = 3 and 4 (outputs/n_le_2/bf_n2_k3.log, bf_n2_k4.log).
- Computer checks for all k (supporting): author_code/tm.py (lens k-n3), a transfer monoid over summaries of partial
  words, reports bad_sets=0 for k = 1..7 and "PERIODIC: R_7 == R_5" (outputs/n_le_2/tm_n2.log); author_code/tmc.c
  (lens tm3-c, written separately in C) at n = 2 over the full 25-letter alphabet reports bad=0 for k = 1..6 and
  "PERIODIC: R_6 == R_4", and author_code/replay.py, a separately written Python replay of the saved dumps, recomputes
  every step and prints REPLAY_OK (outputs/n_le_2/tm3c_n2/). The soundness argument of these programs (summaries,
  domination, periodicity) is in the docstring of author_code/tm.py and in lens tm3-c's method.md
  (WORKSPACE/runs/2026-12-02-1638/attempts/tm3-c/method.md sections 1-3; not copied here); the claim does not rest
  on them.

## R3. Reduction of n = 3 to two cases (S1-S4) [PROVED-HERE, given N2]
S1 (deletion of irrelevant entries; close to Lerner and Lerner's Lemma 1 for k = 3: only acceptable entries and their order matter). Let I be a counterexample with n = 3 and I' the instance obtained by deleting
every list entry (t,i) -> (t+1,j) that lies on no acceptable family of I. Acceptable families of I and I' coincide: a
family of I is acceptable only through entries on it, none of which is deleted; I' has fewer entries, so it has no new
families. So matchings coincide. Blocking compares, for a member a of an acceptable family q, the entry a -> q-successor
with the entry a -> M(a); both lie on acceptable families (q, and a family of M), so both survive, and deleting other
entries does not change the relative order of two surviving entries. Unmatched-ness is the same. So q blocks M in I iff
it blocks M in I', and I' is a counterexample. In I' every entry lies on an acceptable family; call I' reduced. In a
reduced instance an agent is active (nonempty list) iff it lies on an acceptable family, and the top choice of an
active agent is active (the top entry lies on an acceptable family, which contains the top choice).

S2 (no top family; uses N2). A top family is an acceptable family T in which every member's successor is its top
choice. If a reduced counterexample had one, let I_c be the instance on the other 2 agents per type (lists restricted
to them). By N2, I_c has a weakly stable matching M'. Then T together with M' is weakly stable in I: a family f meeting
T at a member a would need a to strictly prefer its f-successor to its top choice, impossible; so f avoids T, is
acceptable in I_c (same entries), has the same partners there, and would block M' in I_c. Contradiction. (Credit: for
k = 3 this is Lerner and Lerner's argument in arXiv 2101.08223v2 section 4, "if the family (v0, v1, v2) enters in a
matching, then these vertices can enter in no blocking triple. But then we again get the case of n = 2"; the
complete-list analogue is in the literature on 3-DSM-CYC (Eriksson, Sjostrand and Strimling 2006; Pashkovich and
Poirrier 2020).)

S3 (cycle structure; the k-type form of Lerner and Lerner's section 4 classification of the rank-1 "basic subgraph" at
k = 3, n = 3: "either a cycle of length 9, or a cycle of length 6 with three edges that lead to this cycle"). In a
reduced counterexample let tau map each active agent to its top choice (active by S1). tau
maps type t into type t+1, so every cycle of tau has length a multiple of k, and tau has at least one cycle if some
agent is active (if none is active there is no acceptable family and the empty matching is weakly stable, so a
counterexample has an active agent). A cycle visits each type the same number of times with distinct agents, so its
length is k, 2k or 3k. A cycle of length k is a top family (excluded by S2). The active agents number at most 3k and
cycles are disjoint, so the cycles of tau are: one cycle of length 3k (then every agent is active), or exactly one cycle
of length 2k (two of length 2k would need 4k agents; 2k + k needs a k-cycle). Call these case 3k and case C2.

S4 (relabelling to normal forms). Relabelling the agents inside each type (a permutation per type, applied to agents
and to list entries) maps counterexamples to counterexamples and reduced instances to reduced instances.
- Case 3k: the cycle visits types 0, 1, ..., k-1, 0, ... in order, 3 times type 0. Write it as a_0 -> a_1 -> ... ->
  a_{3k-1} -> a_0 with a_0 of type 0. Give the agent a_{t+ks} (type t, s = 0, 1, 2) the index s. Then
  tau(t,s) = (t+1,s) for t < k-1, and tau(k-1,s) = (0, s+1 mod 3).
- Case C2: the 2k-cycle a_0 -> ... -> a_{2k-1} -> a_0 with a_0 of type 0; give a_{t+ks} (s = 0, 1) the index s and the
  remaining agent of each type the index 2. Then tau(t,i) = (t+1,i) for t < k-1 and tau(k-1,i) = (0, 1-i), i in {0, 1}.
  The agents with index 2 ("third agents") are arbitrary (possibly inactive); by S2 they do not form a top family, i.e.
  not every (t,2) has top choice (t+1,2). (A top family must be a k-cycle of tau; the agents of index 0, 1 lie on the
  2k-cycle, so a k-cycle could only consist of the third agents.)
So: if some counterexample with n = 3 exists, a reduced, relabelled counterexample in normal form 3k or C2 exists.

## E1. The encoding and the soundness of every clause family [PROVED-HERE]
Encoding 1 (the k-type, incomplete-list extension of Pashkovich and Poirrier's formula F = F_ord AND F_z AND F_stab,
arXiv 1807.05638v2 section 2 [KNOWN skeleton; see CLAIM.md Credits for what E1 adds]; KDSMI4's E1, lens kdsm-sibling
kkernel.py; case options of lens k-n3; written by author_code/kk_tops.py,
author_code/kcegar_tops.py and author_code/kcegar_multi.py, n = 3). Variables, in order of creation:
- L[t,i,x] ("(t,i) lists (t+1,x)"): variable 9t + 3i + x + 1 (so 1..9k);
- R[t,i,x,y] for x < y ("(t,i) ranks x above y" in a linear order of all 3 agents of type t+1): the next 9k variables (numbers 9k+1..18k; R[t,i,x,y] = 9k + 1 + 3(3t+i) + p with p = 0, 1, 2 for the pairs (0,1), (0,2), (1,2)),
  agent by agent ((t,i) in the order t, then i), pairs (0,1), (0,2), (1,2); r(t,i,x,y) = R[t,i,x,y] for x < y and
  -R[t,i,y,x] for x > y;
- S[t,i,x,y] and B[q, part] created as needed (definitions below).
Satisfying assignment from a reduced normal-form counterexample I: L = the entries of I; r = the order "listed entries
in list order, then unlisted entries in index order" (a strict linear order on the 3 agents of type t+1);
S[t,i,x,y] = "x listed and r(x,y)"; B[q, part] = AND over t of s(t, q_t, q_{t+1}, part_t), where s(a, x, None) = L[a,x]
and s(a, x, y) = S[a,x,y]. Each clause family below holds under this assignment:
- E1-a (order clauses): for every agent and every ordered triple (x,y,z) of distinct agents of the next type,
  -r(x,y) v -r(y,z) v r(x,z) (transitivity; with r(x,y) = -r(y,x) built in, a model is a linear order); and for x != y,
  -L[x] v L[y] v r(x,y) (listed before unlisted). Both hold for the linear order above.
- E1-b (top units): for each agent a with a fixed top x = tau(a) of S4 (case 3k: every agent; case C2: indices 0 and
  1): the unit L[a,x] and the units r(a,x,y) for y != x. In I the top of a is listed and first, so both hold.
- E1-c (case C2 only): the single clause OR over t of (-L[t,2,2] v -r(t,2,2,0) v -r(t,2,2,1)), "some third agent does
  not have (t+1,2) as its listed top". True by S4 (the third agents are not a top family).
- E1-d (definitions): S -> L and S -> r for each S variable; B[q,part] -> s(t, q_t, q_{t+1}, part_t) for every t. These
  are implications from a variable to the conjuncts of its definition; they hold for the assignment above.
- E1-e (matching cuts): for a set mu of agent-disjoint k-tuples,
  OR_{f in mu, t} -L[t, f_t, f_{t+1}]  OR  OR_{q : no member of q has part_mu = its q-successor} B[q, part_mu(q)].
  If some family of mu is unacceptable in I, the first part holds. Otherwise mu is a matching of I, which is not weakly
  stable, so some q blocks it. Every member of q strictly prefers its q-successor to its partner, so no member is
  matched to its q-successor; hence q appears in the clause, and B[q, part_mu(q)] is true (each member is unmatched and
  lists its successor, or lists it strictly above its partner, i.e. S is true; the partner is listed, since it lies on
  a family of mu, so "strictly above in the list" equals r). This holds for ANY set mu of agent-disjoint k-tuples, so
  a cut is sound whether or not the program that chose mu found it weakly stable in some model.
Hence a reduced normal-form counterexample of a case satisfies every clause of that case's CNF, and any subset of these
clauses; UNSAT of the case CNF excludes counterexamples of that case.

Which families each certified CNF contains (from the generating options; author_code docstrings and outputs/INDEX.md):
| CNF | written by | families |
|---|---|---|
| k5n3_3k (7a27c1c7...) | kk_tops.py 5 3 --tops 15: complete E1, a cut for each of the 5,428 sets of agent-disjoint 5-tuples (sum over r of C(3,r)^5 (r!)^4 = 1 + 243 + 3888 + 1296), with the 3k top units | E1-a, b, d, e |
| k5n3_c2 (a4250e93...) | kk_tops.py 5 3 --c2: complete E1, all 5,428 cuts, C2 top units and the third-agent clause | E1-a, b, c, d, e |
| k6n3_3k (5ea20b70...) | kcegar_tops.py 6 3 --tops3k: base clauses, 3k top units, 1,885 cuts added by a CEGAR loop (OUTER_UNSAT it=1886, outputs/k6n3_3k/P5_kcegar_tops3k_k6n3_dump.log) | E1-a, b, d, e |
| k6n3_c2 (d37b29cb...) | kcegar_multi.py 6 3 --c2 --multi 8: base clauses, C2 top units, third-agent clause, cuts added by a CEGAR loop, up to 8 per iteration (OUTER_UNSAT it=1211, outputs/k6n3_c2/P5_kcegar_multi8_c2_k6n3.log) | E1-a, b, c, d, e |
None of the certified CNFs was made with the relevance option (--rel), the symmetry option (--sb) or any other option
that adds clauses. What this part relies on: that every clause of each certified CNF belongs to these families. This is checked on the
CNF files themselves by audit/audit_cnf.py (audit/README_AUDIT.md), which re-derives every clause from the variable map
above without the clause-writing code: all four CNFs give "clauses explained N of N" and AUDIT OK (k6n3_c2 has 4,427
matching cuts). A CEGAR loop only chooses WHICH sound cuts to add, so an error in its inner weak-stability check cannot
make a false UNSAT (E1-e). The second encoding
(author_code/enc2.py: one-hot position variables, its own strict-preference variable, its own family enumeration),
written separately from the definitions, also refutes case C2 at k = 5 and k = 6 (outputs/crosscheck_enc2/; NOT NEEDED
FOR THE CLAIM, a guard against an error in either code).

## CUBE. The cube cover for k = 6, case C2 [PROVED-HERE]
For a CNF F and variables v_1..v_j, the 2^j cubes alpha (unit clauses fixing each v_i to one sign) are all assignments
of v_1..v_j. A model of F restricts to exactly one alpha and is a model of F + alpha. So if drat-trim verifies a
refutation of F + alpha for every one of the 2^j alpha, F is unsatisfiable. Here F = objects/k6n3_c2.cnf.gz, j = 6, the
variables 9, 18, 27, 36, 45, 54 (L[(t,2,2)], t = 0..5), the 64 cubes objects/k6n3_c2_cubes.txt. The CNF that
drat-trim read for each cube is F's clauses verbatim followed by the 6 unit clauses, with the header clause count
1574676 + 6 = 1574682 (author_code/stream_cube.py; cube CNFs written to a scratch file and deleted after each cube).
author_code/check_cover.py re-reads the summary and the 64 logs and checks: all 64 sign patterns present with
"result=UNSAT drat=VERIFIED"; each log has exactly one line starting with "s " and it is "s VERIFIED"; each log reports
"and 1574682 clauses"; no WARNING line, no "formula contains empty clause" line; and the lines "detected empty clause",
"finished parsing" and "verification time" are present. Output: "COVER_OK j=6 cubes=64 all UNSAT with drat-trim s
VERIFIED" (outputs/k6n3_c2/check_cover.txt on drat_logs.tar.gz; check_cover_k6c2_dir.txt on the unpacked logs).

## LIFT. Part (b): subdivision [KNOWN device: Lam and Plaxton, section 3.1 and Lemma 1 (one chain of single-entry
dummy agents per list entry; families, matchings and blocking families correspond one to one); restated here as in
KDSMI4's P2 for a base of any dimension k and one chain per entry of one type only, after Lerner and Lerner's remark;
the restatement is PROVED-HERE]
Given a k-DSMI-CYC instance I with n agents per type and a type T whose agents have E entries in total (E <= n),
build I' with k + m types: between T and T+1 insert m new types; for each entry e = (a -> x) of a type-T agent a,
create one fresh agent c_j(e) in each new type j = 1..m; a's list becomes c_1(e) for its entries e, in a's order;
c_j(e) lists only c_{j+1}(e); c_m(e) lists only x. Pad each new type with agents on nobody's list up to n agents.
(i) Acceptable families of I' correspond one to one to those of I: c-agents are determined by the arc a -> x, and an
acceptable family through c_1(e) must continue through c_2(e), ..., c_m(e), x. Padding agents lie on no family.
(ii) Matchings correspond one to one (two families of I' that share a c-agent c_j(e) share its owner a, so disjointness
in I' is disjointness in I). Let M' correspond to M. For an acceptable family F' (corresponding to F): an original
agent not of type T has the same successor and the same partner as in I; a (type T) strictly prefers c_1(e) to its
M'-partner c_1(e') iff it strictly prefers x to M(a) = x' (same order), and a is unmatched in M' iff in M; for c_j(e)
on F': if the arc e is used in M, c_j(e) is matched to its only entry, which is its F'-successor, so it does not
strictly prefer and F' does not block; then a's partner in M is x via e, so F does not block either. If e is not used
in M, c_j(e) is unmatched in M' and strictly prefers its only entry. Hence F' blocks M' iff F blocks M, and I' has a
weakly stable matching iff I has one, with n agents per type.
Applied to objects/k4dsmi_n4.ksm (KDSMI4, n = 4, no weakly stable matching; 4 entries in type 1) with T = type 1 and
m = 1, 2: objects/lift_k5_n4.ksm and objects/lift_k6_n4.ksm. Independently of the lemma, each lift is checked
directly: 8 acceptable families, 22 matchings, weakly_stable=0 (outputs/lifts/indep_lifts_k5_k6_k7.txt by
author_code/indep_check.py; outputs/lifts/KDSMI4_lift_checks.txt by author_code/enum_kdsmi.c).

## CHAIN. The statement [PROVED-HERE, computer-assisted]
Fix k in {5, 6}. n <= 2: N2 (with PAD). n = 3: by S1-S4 a counterexample gives a reduced normal-form counterexample of
case 3k or C2, which satisfies every clause of that case's CNF (E1); both case CNFs are refuted with drat-trim
"s VERIFIED" (k = 6 C2 through CUBE); so none exists. With PAD, every instance with n <= 3 is solvable: part (a).
Part (b): the lift for k has n = 4 and no weakly stable matching. So the least n is exactly 4 for k = 5 and k = 6.
Not used and not claimed: anything for k >= 7 or for all k.
