# Package notes

object/ holds the claim folder of lead result K6CORE (V3R1T4S charter quarry Q35), file for file at
the same relative paths. Every file is a byte copy of the panelled claim folder (sha256 in object/SHA256SUMS,
the claim folder's own manifest, which is itself a byte copy), except:

- code/cert.py: a disclosed publication copy (original sha256 9958f129932df6e89b371f82aef0a0aee502e184c14abb73ada24ef42f312e00). The original names the absolute path of the
  contributor's workspace in its DRAT = '...' line; here that workspace root is replaced by the literal string
  WORKSPACE and a five-line header says so. Used only to call drat-trim; with --nosolve (cert.py) the line is
  never used. verify-it-yourself/check.py does not run these files.
- code/replay.py: a disclosed publication copy (original sha256 55710a7b121acd3c80b0bcf069b1a434dbb305e66c1b65884f1716bca969c30f). The original names the absolute path of the
  contributor's workspace in its DRAT = '...' line; here that workspace root is replaced by the literal string
  WORKSPACE and a five-line header says so. Used only to call drat-trim; with --nosolve (cert.py) the line is
  never used. verify-it-yourself/check.py does not run these files.
- LARGE_FILES.md and this file (PACKAGE_NOTES.md): written by the package builder.

Not shipped: the files listed in LARGE_FILES.md, and code/__pycache__/ (Python bytecode caches, not in the claim
folder's manifest). PREREG.md here is the claim folder's byte copy of the pre-registration; the run folder's
PREREG.md (the same bytes) is how-we-built-it/PREREG.md.
