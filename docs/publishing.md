# Publishing

Pushing a `v*` tag runs `.github/workflows/publish.yml`: lint and tests on
Python 3.10–3.12, the live API smoke test, a wheel build, then upload to PyPI
with Trusted Publishing. No API token is stored.

Only wheels are published.

## Versions

Each package's version is in `vida/<name>/_pkg/VERSION`. The tag must match the
`version` of `vida-sdk` in the root `pyproject.toml`.

PyPI refuses to overwrite a released file, and the workflow uploads every wheel,
so bump all versions together. When a package depends on something new in
another, raise that lower bound in its `pyproject.toml`.

## One-time setup

PyPI needs a trusted publisher for **each** package: `vida-sdk`, `vida-common`,
`vida-media`, `vida-asr`, `vida-translate`, `vida-analyze`, `vida-separation`,
`vida-client` and `vida-agent`. Use a pending publisher for a project that does
not exist yet.

| Field | Value |
|---|---|
| Owner | `Lawrecesss` |
| Repository | `Vida` |
| Workflow | `publish.yml` |
| Environment | `pypi` |

In GitHub, create the `pypi` environment, optionally with a required reviewer.
Add the `OPENROUTER_API_KEY` repository secret for the smoke test.

## Release

```bash
# bump every VERSION file and the version in pyproject.toml
uv lock
git commit -am "Release X.Y.Z"
git tag -a vX.Y.Z -m "vida-sdk X.Y.Z"
git push origin main vX.Y.Z
```
