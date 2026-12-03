"""The leaf layout holds together: listed, packaged and a pure namespace."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _listed() -> list[str]:
    lines = (ROOT / "leaves_path.yaml").read_text().splitlines()
    return [line[2:].strip() for line in lines if line.startswith("- ")]


def test_every_leaf_folder_is_listed():
    found = {f"vida/{path.parent.name}" for path in (ROOT / "vida").glob("*/_pkg")}
    assert set(_listed()) == found


def test_every_leaf_is_packaged_the_same_way():
    for leaf in _listed():
        pkg = ROOT / leaf / "_pkg"
        assert (pkg / "VERSION").read_text().strip()
        assert f'name = "vida-{Path(leaf).name}"' in (pkg / "pyproject.toml").read_text()
        assert (pkg / "setup.py").resolve() == ROOT / "leaf_setup.py"


def test_versions_move_together():
    """PyPI refuses a re-upload, and a release uploads every wheel."""
    root = (ROOT / "pyproject.toml").read_text()
    version = re.search(r'^version = "(.+)"$', root, re.MULTILINE).group(1)
    for leaf in _listed():
        assert (ROOT / leaf / "_pkg" / "VERSION").read_text().strip() == version, leaf


def test_vida_stays_a_namespace():
    assert not (ROOT / "vida" / "__init__.py").exists()
