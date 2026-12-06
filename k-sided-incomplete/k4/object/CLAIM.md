# CLAIM KDSMI4 (lead of charter quarry Q35 cyclic-3dsm-smallest-counterexample; run 2026-12-02-1149, claim folder 2026-12-02-1349)

target id: cyclic-3dsm-smallest-counterexample (lead KDSMI4, pre-registered in PREREG.v2.md and narrowed by PREREG.v3.md of the run folder; a lead
result under the charter's FOLLOW THE BREAKTHROUGH rule, not a rung of the Q35 ladder)

## One sentence
The least number n of agents per type for which cyclic four-dimensional stable matching with incomplete lists
(4-DSMI-CYC) has an instance with no weakly stable matching is exactly 4, and for every k >= 4 there is a k-DSMI-CYC
instance with n = 4 and no weakly stable matching (answering, for n = 4 and every k >= 4 and for n = 3 at k = 4, the
question Lerner and Lerner left open).

## Model (criterion of the lead, PREREG.v2.md section 1, quoted)
"Model: cyclic k-dimensional stable matching with incomplete lists (k-DSMI-CYC) as in Lam and Plaxton (Theory of
Computing Systems 2022, section 2.1): k agent types in a cycle, n agents per type (types may contain agents whose
lists are empty or who appear on no list, as Lam and Plaxton allow by padding), each agent has a strict list over a
subset of the next type; a matching is a set of agent-disjoint families in which every agent lists its successor; an
unmatched agent prefers every agent on its list; a family blocks a matching if every member strictly prefers its
successor in the family to its partner in the matching; a matching is weakly stable if no family blocks it."
Lerner and Lerner's own definition for k = 3 (arXiv 2101.08223v2, section 2) is the same: the rank R_M(v) of an
unmatched agent is +infinity, and a triple blocks if it is a cycle of the acceptability graph with r(v,v') < R_M(v),
r(v',v'') < R_M(v'), r(v'',v) < R_M(v'').

## The open question (SOURCES.md)
Lerner and Lerner, arXiv 2101.08223v2, section 5, and the same sentence in their Discrete Mathematics, Algorithms and
Applications manuscript: "Therefore, for any k > 2, we have constructed an instance of problem k-DSMI-CYC with n = 5
with no stable matching (where lists of preferences of two women, two men, and two dogs that are not shown in Fig. 2
can be arbitrary). The question about the existence of such counterexamples for n = 3 and n = 4 still remains open."
(For k = 3 their own theorem gives n = 3 and proves none below; so the open part is k >= 4.)

## Claim (PREREG.v2.md section 1, parts (a)-(c))
(a) objects/k4dsmi_n4.ksm (sha256 97a723da327948240e14257e75e3e577942215596ade492378daf256b1fb4202), a 4-DSMI-CYC
    instance with n = 4 agents per type, has no weakly stable matching: it has 8 acceptable families and 22 matchings
    (the empty matching included) and each is blocked (objects/cert_table_k4n4.txt gives one blocking family per
    matching). objects/k4dsmi_n4_padfilled.ksm gives the two agents that nobody lists (type 1 agent 3, type 3 agent 3)
    complete lists; it also has no weakly stable matching (they lie on no acceptable family).
(b) For every k >= 4 there is a k-DSMI-CYC instance with n = 4 and no weakly stable matching: subdivide the four
    type-1 arcs of (a) (PROOFS.md, P2); objects/lift_k5_n4.ksm .. lift_k8_n4.ksm are the lifts for k = 5..8.
(c) Every 4-DSMI-CYC instance with n = 3 has a weakly stable matching (computer-assisted: objects/k4n3_sb.cnf.gz,
    sha256 of the uncompressed CNF 412e127dbb7bbefae79cadfe6e0e30508b4e96eb80bd6835fc69c725892eb011, is UNSAT; DRAT
    proof checked by drat-trim; a second, separately written encoding (author_code/kk2.py) is UNSAT, but it uses
    the same WLOG criteria as P4-P5, so it is separate code, not an independent symmetry argument; PROOFS.md P3-P5
    argue that every clause is sound). By padding (PROOFS.md P6) every instance with n <= 3 has one. With (a): the least n for k = 4 is
    exactly 4. With (b): for every k >= 5 it is at most 4; for k = 5 it is 3 or 4 (n = 2 at K = 5: outputs/kk2_n2_drat.txt, second block; outputs/kk2_n2_drat_LABELS.txt).
    (Scope as narrowed by PREREG.v3.md, written before any review of this claim.)
Not claimed: anything about k >= 5 with n = 3; a lower bound for k >= 6; complete lists; 3-DSM-CYC at size 6.

## Labels
(a) NUMERICAL, exact (exhaustive enumeration of one finite instance); (b) PROVED-HERE (subdivision lemma, re-proved
from Lerner and Lerner's remark) plus exhaustive checks of the lifts for k = 5..8; (c) PROVED-HERE, computer-assisted.

## Credits
Lam and Plaxton (model, k-DSM-CYC); Lerner and Lerner (the question, the subdivision idea, the k = 3 minimal
instances); Biro and McDermid 2010 (3-DSMI-CYC instance with n = 6); Hofbauer (complete lists: every k-DSM-CYC
instance with at most k + 1 agents per type has a weakly stable matching, as quoted by Lam and Plaxton; not used here);
CaDiCaL (Biere et al.) through python-sat (Ignatiev et al.); drat-trim (Heule et al.).

## Files
objects/ (instances, certificate table, CNF), outputs/ (saved outputs of the lens's runs), author_code/ (the lens's
programs), PROOFS.md, REPRODUCE.md, SOURCES.md, SHA256SUMS.txt. The .ksm format: first line "k n"; then one line per
agent "t i : x1 x2 ..." (agent i of type t lists agents x1, x2, ... of type t+1 mod k, best first); '#' starts a comment.
