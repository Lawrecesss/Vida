# Develop

```bash
make install
make test                           # offline; network calls are stubbed
make lint
uv run pytest vida/asr/test -q      # one package
```

Tests live in each package's `test/` folder. Repository-wide checks and shared
helpers live in `testing/`. Tests needing sample media skip until `git lfs pull`.

`VIDA_LIVE_SMOKE=1 uv run pytest vida/client/test/test_live_smoke.py` calls the
real OpenRouter API. Run it after changing a default model id.

Pull requests run the checks in `.github/workflows/ci.yml`.

## Layout of a package

```
vida/<name>/
  *.py            source, imported as vida.<name>
  test/           tests, not shipped
  _pkg/
    VERSION       edit to release
    pyproject.toml  name, dependencies, extras
    setup.py      symlink to ../../../leaf_setup.py
```

## Add a package

1. Create `vida/<name>/` with an `__init__.py`.
2. Create `_pkg/` with `VERSION`, `pyproject.toml` (project name `vida-<name>`,
   copied from a neighbour) and the link:
   `ln -s ../../../leaf_setup.py vida/<name>/_pkg/setup.py`
3. Add `- vida/<name>` to `leaves_path.yaml`.
4. In the root `pyproject.toml`, add it to `[tool.uv.sources]`, and to the
   `vida-sdk` dependencies or an extra.
5. Add `-e ../vida/<name>/_pkg` to `backend/requirements.txt` if the backend
   needs it.
6. `uv lock && make install && make test`

Never create `vida/__init__.py`.

## Build wheels

```bash
make wheels                         # everything into dist/
```
