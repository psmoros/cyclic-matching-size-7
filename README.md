# A size-7 instance with no weakly stable matching for three-sided matching with cyclic preferences

Review draft, 1 December 2026. Not peer reviewed.

Archived at Zenodo: https://doi.org/10.5281/zenodo.24736251 (all versions; v1.0 is 10.5281/zenodo.24736252).

**Claim.** The instance in `instance_n7.txt` (7 men, 7 women, 7 dogs; men rank women, women rank dogs, dogs rank
men; complete strict lists) has no weakly stable matching: each of its 7!^2 = 25,401,600 matchings is blocked by a
triple (m, w, d) in which m strictly prefers w to his woman, w strictly prefers d to her dog, and d strictly prefers
m to its man.

**Context.** This is Problem 11 of Knuth's *Mariages stables* (1976). The smallest published instance without a
weakly stable matching has size 20 (Lerner, Discrete Applied Mathematics 2023, arXiv:2107.10102); a recent preprint
gives size 13 (Atashbar, https://hexagonmath.org/2612.00098v1). Every instance of size at most 5 has a weakly stable
matching (Pashkovich and Poirrier, arXiv:1807.05638). So the least size is 6 or 7. Size 6 is open.

## Files

| file | what it is |
|---|---|
| `note.pdf`, `note.tex` | three-page note: statement, the instance, how it was checked, credits |
| `instance_n7.txt` | the instance |
| `verify.py` | exhaustive search from the definition (Python 3, standard library only) |
| `control_n7.txt`, `control_n7_matching.txt` | positive control: one swap in one list gives an instance with 409 weakly stable matchings |
| `certificate/instance.cnf` | propositional formula satisfied by every weakly stable matching of the instance |
| `certificate/instance.drat` | DRUP refutation of that formula |
| `certificate/check_certificate.py` | rebuilds the formula from the instance, compares it, and replays the refutation (standard library only) |
| `SHA256SUMS` | checksums of the note, instance, control, program and certificate files |

## Check it yourself

```
python3 verify.py                              # a few seconds
python3 verify.py instance_n7.txt --plain      # all 25,401,600 matchings, no pruning; under a minute
python3 certificate/check_certificate.py       # a few seconds; last line PASS
drat-trim certificate/instance.cnf certificate/instance.drat     # optional, needs drat-trim; prints "s VERIFIED"
```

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

That 7 is the least size; that the instance is unique or canonical. There is no proof that can be checked by hand.

## AI assistance

The instance, the programs and the text were produced with Claude (Anthropic), running in an automated workflow set up
and directed by the author, and were re-checked there by separate review passes and separately written programs. The
claim and its presentation remain the author's responsibility.

## Licence

Text and data: CC BY 4.0. Programs: MIT.

Pavlos Moros, independent researcher, San Francisco, CA, USA. ORCID 0009-0004-8130-5304.
