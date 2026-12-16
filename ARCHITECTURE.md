# Thinking Toolkit

```mermaid
flowchart LR
  ValidateCI --> Validator
  ValidateCI --> Tests
  ReleaseCI --> BuildCLI
  BuildCLI --> Validator
  BuildCLI --> Tests
  BuildCLI --> Archive[Archive functions]
  Tests --> Archive
  Tests --> Validator
  Tests --> Updater
  Archive --> Payload
  Installer --> Payload
  Updater --> VerifiedRelease
  Payload --> Skill
  Skill --> Catalog[Model index]
  Skill --> Selection
  Skill --> Combinations
  Skill --> Logic
  Catalog --> Cards
  Selection --> Cards
```

## Modules

| Module | Owns | Depends on |
|---|---|---|
| SKILL.md | Routing by request type and application | Model index, selection guides, combinations and logic guides |
| references/catalog.md | Model index: names and aliases for named requests | 31 standalone Markdown cards |
| references/selection.md, references/selection/*.md | Automatic selection, one guide per category | 31 standalone Markdown cards |
| references/combinations.md | Optional multi-model sequences | Cards it names |
| references/*.md cards | Procedures and examples | No executable imports |
| logic/overview.md | Review, fix and solve modes | formal-validity.md, induction.md and fallacies.md |
| logic/formal-validity.md | Deductive validity | Local instructions |
| logic/induction.md | Evidence and generalization | Local instructions |
| logic/fallacies.md | Classification of reasoning errors | Local instructions |
| agents/openai.yaml | Host metadata | Skill identity |
| install.sh | Copy installation | Shell utilities and local payload |
| update.py | Verification, comparison, upgrade and rollback | Python standard library, gh and release assets |
| scripts/validate_skill.py | Repository invariants | Python standard library and checkout |
| scripts/measure_context.py | Prescribed-read footprint for evaluation | Python standard library and checkout |
| scripts/build_release.py | Deterministic archive and checksum | VERSION, payload, standard library and CLI preflight |
| tests/test_validate_skill.py | Validator regression cases | Validator and temporary copies |
| tests/test_release_tools.py | Archive, update and rollback checks | Builder functions, updater and simulated release commands |
| validate.yml | Pull request checks | Validator, tests and reproducibility comparison |
| release.yml | Tagged releases | Checked build and gh |

The builder entry point runs discovery as a subprocess. Tests import archive
functions without invoking the CLI. No Python import points back to a test,
including dynamic file imports. Documentation cross-references are navigation.
No layer skip or disposable single-caller wrapper was found. The separate
installer and updater checks keep the installed package independent of scripts.

## Priorities

Non-merge touches through f90c774 come from `git log --no-merges --format= --name-only`.
The localized guides and agent rules have seven each but do not execute
validation. Rank tied findings by the number of repeated operations.

1. Validator (5) resolves the project root again for every local link.
2. Validator (5) folds each forbidden term for every text file.
3. Validator (5) scans the category list for every expected count.
4. Validator (5) repeats the contents threshold for catalog and cards.
5. Validator tests (3) repeat temporary directory management in 15 cases.

## Evidence

Run `python3 scripts/build_release.py` with a separate output directory per
step. This runs validation and unittest discovery. Compare the archive and
SHA256SUMS to the baseline with cmp. All five new cases passed against the
original validator. Count all tracked text including the final line. The
largest file is scripts/validate_skill.py. Count cycles in local Python imports.

| Step | Tests | Largest text | Above 500 | Cycles |
|---|---:|---:|---:|---:|
| f90c774 | 22 | 399 | 0 | 0 |
| Resolve the project root once per link scan | 23 | 400 | 0 | 0 |
| Fold forbidden terms once per project scan | 24 | 401 | 0 | 0 |
| Count model categories in one pass | 25 | 402 | 0 | 0 |
| Apply one contents threshold to cards and catalog | 26 | 403 | 0 | 0 |
| Let the copy fixture own temporary directory cleanup | 27 | 403 | 0 | 0 |

## Review against f90c774

Only the validator, its tests and this document changed. Public validator
signatures and diagnostic ordering are preserved. The private contents check
has two callers. No installer, update, verification or release rule changed.
The resulting archive SHA-256 matches the original after each step.

`bfdbccea5cb756c4e1a707e4940871e9526d1de66c43b85bcde6f3908becac4c`
