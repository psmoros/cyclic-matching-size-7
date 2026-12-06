# CNF clause audit (added after the kit's step-5 review)

audit_cnf.py was written by the step-5 reviewer (a fresh Opus 5.5 subagent) from PROOFS.md E1 alone, without the
clause-writing programs. For one certified CNF it decodes every auxiliary variable from its definition clauses, sorts
EVERY clause into one of the families E1-a to E1-e, rebuilds the set mu of each matching cut from its negative L
literals, checks that mu is a set of agent-disjoint k-tuples, recomputes the cut from scratch and requires exact
equality. Anything else is reported as unexplained.

usage: python3 audit_cnf.py ../objects/FILE.cnf.gz K CASE   (K = 5 or 6, CASE = 3k or c2; stdlib only)

Saved outputs (last lines):
- audit_k5n3_3k.out: clauses explained 301078 of 301078; cuts 5428; AUDIT OK
- audit_k5n3_c2.out: clauses explained 301064 of 301064; cuts 5428; E1-c clauses 1; AUDIT OK
- audit_k6n3_3k.out: clauses explained 929263 of 929263; cuts 1885; AUDIT OK
- audit_k6n3_c2.out: clauses explained 1574676 of 1574676; cuts 4427; E1-c clauses 1; AUDIT OK
The reviewer also checked that three deliberate corruptions of k5n3_3k (a B literal dropped from a cut, an L literal
changed, a unit flipped) each make the audit fail.
