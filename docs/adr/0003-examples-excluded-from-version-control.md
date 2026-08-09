# Vendored RefactoringGuru examples excluded from version control

This repository is public, and the vendored example implementations under
`docs/reference/examples/` are licensed CC BY-NC-ND 4.0. That folder is
therefore listed in `.gitignore`, kept on disk for local reading, and restored
by the two clone commands recorded in `docs/README.md`.

## Consequences

The NoDerivatives term would be violated mechanically rather than
theoretically, because the pre-commit hooks installed at the repository root
run ruff and Prettier across the tree and would reformat that source. The
NonCommercial term would additionally conflict the moment the product took a
paying user, which is a plausible future for a project of this kind. GitHub
reports the licence of both upstream repositories as unidentified, since each
uses a `LICENSE.txt` carrying a custom header rather than a recognised
template, so tooling reading repository metadata would flag this project as
well. Nothing of substance is lost, because every pattern entry in
`docs/reference/design-patterns.md` already links to its source on GitHub.
