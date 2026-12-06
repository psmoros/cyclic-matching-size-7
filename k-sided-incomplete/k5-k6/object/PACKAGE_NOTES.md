# Package notes

object/ holds the claim folder of lead result KDSMI56 (V3R1T4S charter quarry Q35 lead), file for file at the
same relative paths, every file a byte copy of the claim folder (sha256 in object/SHA256SUMS.txt, the claim folder's
own manifest), except: files over 1 MB (object/LARGE_FILES.md: the CNFs, with sha256), two withheld programs
(object/WITHHELD.md, with sha256) and one disclosed publication copy (object/PUBLICATION_COPIES.txt, original sha256):
in author_code/kk_tops.py two comments that named the top-family argument by an internal name read
'top-family argument, PROOFS.md S2'; nothing else changed. Files that were already publication copies inside the
claim folder are listed in object/PUBLICATION_COPIES.txt of the claim (claim root, PUBLICATION_COPIES.txt). Added by the
package builder: object/SHA256SUMS (a byte copy of SHA256SUMS.txt under the name the checker reads),
PUBLICATION_COPIES.txt (this package's list), WITHHELD.md, LARGE_FILES.md and this file.
