# Workflows

`publish.yml` releases on a `v*` tag. Setup and steps are in
[docs/publishing.md](../../docs/publishing.md).

Tests stub the network; the smoke job is the check against the live API. Sample
media is in Git LFS, which the test job fetches.
