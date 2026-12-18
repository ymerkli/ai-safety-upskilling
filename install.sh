#!/usr/bin/env bash
# Set up this repo from scratch (safe to re-run):
#   1. Python env via uv, with all chapter extras. This installs arena-lib (ARENA's shared
#      helpers) from GitHub at the commit pinned in pyproject.toml.
#   2. pre-commit hooks.
#   3. The ARENA_materials/ reference clone (git-ignored), checked out at that same commit.
#   4. .env from .env.example, if missing.
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v uv >/dev/null; then
    echo "uv not found. Install it: https://docs.astral.sh/uv/getting-started/installation/" >&2
    exit 1
fi

ARENA_REPO=https://github.com/ARENA-education/ARENA_materials.git
ARENA_COMMIT=$(sed -nE 's|.*ARENA_materials@([0-9a-f]{40}).*|\1|p' pyproject.toml)
if [ -z "$ARENA_COMMIT" ]; then
    echo "Could not find the arena-lib commit in pyproject.toml" >&2
    exit 1
fi

echo "==> Installing Python deps (incl. arena-lib @ ${ARENA_COMMIT:0:7} from GitHub)"
uv sync --all-extras

echo "==> Installing pre-commit hooks"
uv run pre-commit install

echo "==> ARENA_materials reference clone @ ${ARENA_COMMIT:0:7}"
if [ ! -d ARENA_materials/.git ]; then
    git clone "$ARENA_REPO" ARENA_materials
fi
if [ "$(git -C ARENA_materials rev-parse HEAD)" != "$ARENA_COMMIT" ]; then
    git -C ARENA_materials fetch origin
    git -C ARENA_materials checkout "$ARENA_COMMIT"
fi

if [ ! -f .env ]; then
    cp .env.example .env
    echo "==> Created .env: add your API keys there"
fi

echo "Done. Use .venv/bin/python as the Jupyter kernel."
