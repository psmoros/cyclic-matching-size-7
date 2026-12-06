# A size-7 instance with no weakly stable matching for three-sided matching with cyclic preferences

Review draft, version 1.1, 6 December 2026 (version 1.0: 1 December 2026). Not peer reviewed.

Archived at Zenodo: https://doi.org/10.5281/zenodo.24736251 (all versions; v1.0 is 10.5281/zenodo.24736252).

**Claim.** The instance in `instance_n7.txt` (7 men, 7 women, 7 dogs; men rank women, women rank dogs, dogs rank
men; complete strict lists) has no weakly stable matching: each of its 7!^2 = 25,401,600 matchings is blocked by a
triple (m, w, d) in which m strictly prefers w to his woman, w strictly prefers d to her dog, and d strictly prefers
m to its man.

**Context.** This is Problem 11 of Knuth's *Mariages stables* (1976). The smallest published instance without a
weakly stable matching has size 20 (Lerner, Discrete Applied Mathematics 2023, arXiv:2107.10102); a recent preprint
gives size 13 (Atashbar, https://hexagonmath.org/2612.00098v1). Every instance of size at most 5 has a weakly stable
matching (Pashkovich and Poirrier, arXiv:1807.05638). So the least size is 6 or 7. Size 6 is open.

**New in version 1.1** (Section 4 of the note; all computer-assisted, none peer reviewed). Nothing about the size-7
instance, its programs or its certificate has changed.

1. Two further instances of size 7, posted by T. Atashbar on 3 December 2026 in versions 2.0 and 2.1 of his preprint
   (https://doi.org/10.5281/zenodo.24765462, https://doi.org/10.5281/zenodo.24798973), are recorded in
   `other-instances/`. `verify.py` finds no weakly stable matching in either, and `compare_instances.py` finds that
   neither is this note's instance renamed or rotated.
2. Size 6: every complete instance of size 6 that contains a core of size 3 has a weakly stable matching (folder
   `size6-core/`). Instances of size 6 without a core are not covered, so the least size is still 6 or 7.
3. More than three kinds of agents, with incomplete lists (a question at the end of Lerner and Lerner,
   arXiv:2101.08223): the least number of agents of each kind for which some instance has no weakly stable matching
   is exactly 4 for 4, 5 and 6 kinds, and at most 4 for 7 or more (folder `k-sided-incomplete/`).

## Files

| file | what it is |
|---|---|
| `note.pdf`, `note.tex` | the note: statement, the instance, how it was checked, the version 1.1 additions, credits |
| `instance_n7.txt` | the instance |
| `verify.py` | exhaustive search from the definition (Python 3, standard library only) |
| `control_n7.txt`, `control_n7_matching.txt` | positive control: one swap in one list gives an instance with 409 weakly stable matchings |
| `certificate/instance.cnf` | propositional formula satisfied by every weakly stable matching of the instance |
| `certificate/instance.drat` | DRUP refutation of that formula |
| `certificate/check_certificate.py` | rebuilds the formula from the instance, compares it, and replays the refutation (standard library only) |
| `compare_instances.py` | tests whether two instances are the same up to renaming agents and rotating the kinds (standard library only) |
| `other-instances/` | Atashbar's two instances of size 7 (CC BY 4.0, his), converted to the format used here |
| `size6-core/` | version 1.1: the size-6 statement, its data and `verify-it-yourself/run_checks.sh` |
| `k-sided-incomplete/k4`, `k-sided-incomplete/k5-k6` | version 1.1: the instances, formulas and a checking script for 4 kinds, and for 5 and 6 kinds |
| `SHA256SUMS` | checksums of the note, instance, control, program, certificate and `other-instances` files; each added folder has its own |

## Check it yourself

```
python3 verify.py                              # a few seconds
python3 verify.py instance_n7.txt --plain      # all 25,401,600 matchings, no pruning; under a minute
python3 certificate/check_certificate.py       # a few seconds; last line PASS
drat-trim certificate/instance.cnf certificate/instance.drat     # optional, needs drat-trim; prints "s VERIFIED"
python3 compare_instances.py                   # version 1.1: instantly; three lines NOT isomorphic
(cd size6-core && sh verify-it-yourself/run_checks.sh)             # version 1.1: under a minute; last line PASS
(cd k-sided-incomplete/k4 && sh verify-it-yourself/run_checks.sh)  # seconds; last line PASS
(cd k-sided-incomplete/k5-k6 && sh verify-it-yourself/run_checks.sh)
```

The three added folders are the working packages of the automated workflow, shipped as they were checked; their text
uses the workflow's internal labels, and each script prints NOT CHECKED for the steps it does not repeat (the large
proof files are not shipped; the commands to regenerate them are in each folder's `object/REPRODUCE.md`).

Expected output of the first command:

```
instance_n7.txt: n = 7, exhaustive search (1667998 partial matchings visited), weakly stable matchings: 0
control_n7.txt: n = 7, exhaustive search (1675924 partial matchings visited), weakly stable matchings: 409
control_n7_matching.txt on control_n7.txt: weakly stable = True
control_n7_matching.txt on instance_n7.txt: weakly stable = False
```

## File format

First line: n. Then n lines for the men (each a ranking of the women 0..n-1, most preferred first), n lines for the
women (rankings of the dogs), n lines for the dogs (rankings of the men). Text after `#` is a comment.

## Not claimed

That 7 is the least size; that the instance is unique or canonical; anything about instances of size 6 without a
core. There is no proof that can be checked by hand.

## AI assistance

The instance, the programs and the text were produced with Claude (Anthropic), running in an automated workflow set up
and directed by the author, and were re-checked there by separate review passes and separately written programs. The
claim and its presentation remain the author's responsibility.

## Licence

Text and data: CC BY 4.0. Programs: MIT.

Pavlos Moros, independent researcher, San Francisco, CA, USA. ORCID 0009-0004-8130-5304.
