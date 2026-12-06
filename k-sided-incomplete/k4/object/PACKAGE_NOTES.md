# Package notes

object/ holds the claim folder of lead result KDSMI4 (V3R1T4S charter quarry Q35 lead), file for file at the
same relative paths, every file a byte copy of the panelled claim folder (sha256 in object/SHA256SUMS.txt, the
claim folder's own manifest), except: three disclosed publication copies (PUBLICATION_COPIES.txt lists each with the
original's sha256; in each, the temporary-folder prefix reads 'TMPDIR/' and one first line says so) and two withheld
files (WITHHELD.md, with sha256). Added by the package builder: object/SHA256SUMS (a byte copy of SHA256SUMS.txt
under the name the checker reads), PUBLICATION_COPIES.txt, WITHHELD.md and this file.

panel/: reproduce.md, novelty.md and criterion.md are publication copies of the panel files (each first line names
the original's sha256): the contributor's workspace prefix reads 'WORKSPACE' and the temporary-folder prefix
'TMPDIR/'; nothing else changed. gate.md is a byte copy.

Wording refinements asked by the NOVELTY skeptic (panel/novelty.md, 'Quote and credit checks') and not applied to
the panelled bytes: (1) the chain-of-dummy-agents device goes back to Lam and Plaxton's section 3 reduction from
3-DSMI-CYC to k-DSMI-CYC; the size-preserving subdivision form is Lerner and Lerner's; (2) cite the journal
article as Discrete Mathematics, Algorithms and Applications, online 2022, vol. 15 no. 3 (2023),
doi 10.1142/S1793830922500951.
