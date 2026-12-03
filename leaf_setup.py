"""The one setup script of every leaf; each ``vida/<leaf>/_pkg/setup.py`` links here.

A leaf's folder name is its import name: ``vida/asr`` builds ``vida-asr``, which
provides ``vida.asr``. ``vida`` itself is a namespace and no wheel ships a
``vida/__init__.py``. Names and dependencies live in ``_pkg/pyproject.toml``.
"""

import os

from setuptools import find_namespace_packages, setup

# Not realpath: the link's own location is what says which leaf is being built.
PKG_DIR = os.path.dirname(os.path.abspath(__file__))
LEAF = os.path.basename(os.path.dirname(PKG_DIR))
SOURCE = ".."

with open(os.path.join(PKG_DIR, "VERSION"), encoding="utf-8") as handle:
    version = handle.read().strip()

subpackages = find_namespace_packages(
    where=os.path.join(PKG_DIR, SOURCE),
    exclude=["_pkg*", "test*", "build*", "*__pycache__*", "*.egg-info*"],
)

os.chdir(PKG_DIR)
setup(
    version=version,
    packages=[f"vida.{LEAF}", *(f"vida.{LEAF}.{name}" for name in subpackages)],
    package_dir={f"vida.{LEAF}": SOURCE},
)
