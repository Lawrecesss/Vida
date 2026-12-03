# Workflows

`ci.yml` runs on pull requests and `main`: lint and lockfile, tests on Python
3.10–3.12, wheel installs, frontend lint and build, and Docker startup. It needs
no secrets.

`publish.yml` releases on a `v*` tag. Setup and steps are in
[docs/publishing.md](../../docs/publishing.md).

Tests stub the network; the smoke job is the check against the live API. Sample
media is in Git LFS, which the test job fetches.
