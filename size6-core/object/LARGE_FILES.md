# Files of the claim folder not shipped here (kit/SUBMIT.md section 1)

They stay on the contributor's machine (the claim folder of lead K6CORE); no public archive exists yet.
Each line: path in the claim folder (the same relative path as in object/), size in bytes, sha256 of the file
(the sha256 of each also appears in object/SHA256SUMS, the claim folder's own manifest).

## Certificates (the 6 cube CNFs, gzipped, and the 3 saved DRAT proofs, gzipped)

The CNFs are left out because verify-it-yourself/check.py regenerates each one from its cube definition and
matching list and compares its sha256 with cubes/cubes_all.tsv; the proofs are over 1 MB each. The sha256 of
the uncompressed CNFs and of all 6 proofs (including the 3 proofs that are not in the claim folder either) are
in cubes/README.md.

- cubes/CORE6_H_S0/CORE6_H_S0.cnf.gz  912561  e0f0edf29944260f79be2caa036e0c194b86e6a1580afac8d465ed435e915bda
- cubes/CORE6_H_S1/CORE6_H_S1.cnf.gz  796167  3a676fafab52e781b962ea9ecd63ecb0c2b50057d4dd79a162d0e275a2b5bf3b
- cubes/CORE6_H_S1/CORE6_H_S1.drat.gz  19043050  29da2aa262e3df729c7e06ce2aea39fd7311c71dca31501b59d269ab0e5b8f1f
- cubes/CORE6_K3_00_S0/CORE6_K3_00_S0.cnf.gz  814205  b9b7253822aa27d703efa882a7bf31fdbba20fa532e120c749eb58b52dffe57d
- cubes/CORE6_K3_00_S1/CORE6_K3_00_S1.cnf.gz  694224  e68de1cb341f6ac912cdab8bcbffad32a329df26e0d845f7925001928bd4bc80
- cubes/CORE6_K3_00_S1/CORE6_K3_00_S1.drat.gz  16837710  e02ac96763c85a2d89434539820c407c75f9e2b98f26247f92270b85aaea07c8
- cubes/CORE6_K3_02_S0/CORE6_K3_02_S0.cnf.gz  804621  cc62c815877a8e99e5fcb932dcb35ae2c26f2b77bcbf6a046a8949be1143c36d
- cubes/CORE6_K3_02_S1/CORE6_K3_02_S1.cnf.gz  788050  d2475b6aac16f6b1bfa1ded9d609fdf2cb517915b8f87ad63f995c6dab38feaa
- cubes/CORE6_K3_02_S1/CORE6_K3_02_S1.drat.gz  19827585  da61d30ea01fc8b49ac6bea6126e2ed18c158c2af27cf0d2948e9b5ba9538873

## Third-party pages (kit/SUBMIT.md: no third-party pages copied in)

Saved copies of the status-source pages; URL, fetch time and sha256 are in scout/scout.md and
the-record-we-beat/record.md.

- scout/abs_2107.10102.html  41497  46be4298fb12ba23ce9d63919d8b766eb4c57d51b0170e80a21e199b95da1363
- scout/gh_atashbar_repo.html  257080  8ca3e20865ab12dde194f8f199d80724b1cc9640823b30717eb7e0453a854611
- scout/hexagon_2612.00098.html  101761  361631f151317114373d39d67629d633b2f57563431011043ce8918cad29e8b0
