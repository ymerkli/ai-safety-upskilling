"""Helpers for working on cherry-picked ARENA exercises in `arena/`.

ARENA's own `arena_lib.setup()` assumes it runs inside a full ARENA clone, and otherwise
*downloads the whole chapter into the current directory*. Our layout is flatter
(`arena/<chapter>/<part>/` instead of `<chapter>/exercises/<part>/`), so:

- `setup()` replaces `arena_lib.setup()`: it puts the chapter directory on `sys.path` so
  ARENA-style imports like `import part2_cnns.tests as tests` keep working, and
  loads API keys from the repo-root `.env`.
- `pick()` (CLI: `uv run arena-pick <chapter> <part>`) copies a section from the local
  `ARENA_materials/` clone and rewrites its `arena_lib.setup(...)` calls to use `setup()`.
"""

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
ARENA_DIR = REPO_ROOT / "arena"
UPSTREAM_DIR = REPO_ROOT / "ARENA_materials"

# `exercises_dir, section_dir = arena_lib.setup("0.1")` -> `... = setup(<start>)`
_SETUP_CALL = re.compile(r"^(?P<lhs>.*=\s*)arena_lib\.setup\([^)]*\)\s*$", re.MULTILINE)
# First cell of every ARENA notebook: fetches arena_lib when it isn't installed.
_BOOTSTRAP_MARKER = 'find_spec("arena_lib")'


def find_chapter_dir(start: Path | str | None = None) -> Path:
    """Return the nearest `arena/chapter*` directory at or above `start` (default: cwd)."""
    start = Path(start or Path.cwd()).resolve()
    for p in (start, *start.parents):
        if p.name.startswith("chapter") and p.parent.name == "arena":
            return p
    raise FileNotFoundError(f"No arena/chapter* directory at or above {start}")


def setup(start: Path | str | None = None) -> tuple[Path, Path]:
    """Make ARENA-style imports work. Returns `(chapter_dir, section_dir)`.

    Replaces ARENA's `exercises_dir, section_dir = arena_lib.setup("0.1")`. `start` is the
    section directory or a file in it (pass `__file__` from scripts); defaults to cwd.
    """
    start = Path(start or Path.cwd()).resolve()
    section_dir = start.parent if start.is_file() else start
    chapter_dir = find_chapter_dir(section_dir)
    load_dotenv(REPO_ROOT / ".env")  # never overrides variables already set
    if str(chapter_dir) not in sys.path:
        sys.path.insert(0, str(chapter_dir))
    return chapter_dir, section_dir


def rewrite_py(source: str) -> str:
    """Rewrite `arena_lib.setup(...)` in a script to `aisafety.arena.setup(__file__)`."""
    return _SETUP_CALL.sub(r"from aisafety.arena import setup\n\n\g<lhs>setup(__file__)", source)


def rewrite_notebook(nb: dict) -> dict:
    """Drop the arena_lib bootstrap cell and rewrite `arena_lib.setup(...)` to `setup()`.

    Also strips the code-only fields (`execution_count`, `outputs`) ARENA leaves on markdown
    cells: they're invalid nbformat, and ruff refuses to lint such notebooks.
    """
    cells = []
    for cell in nb["cells"]:
        src = "".join(cell["source"])
        if cell["cell_type"] == "code":
            if _BOOTSTRAP_MARKER in src:
                continue
            new = _SETUP_CALL.sub(r"from aisafety.arena import setup\n\n\g<lhs>setup()", src)
            if new != src:
                cell = {**cell, "source": new.splitlines(keepends=True)}
        else:
            cell = {k: v for k, v in cell.items() if k not in ("execution_count", "outputs")}
        cells.append(cell)
    return {**nb, "cells": cells}


def pick(chapter: str, part: str, upstream: Path = UPSTREAM_DIR, dest: Path = ARENA_DIR) -> Path:
    """Copy `<upstream>/<chapter>/exercises/<part>` to `<dest>/<chapter>/<part>`.

    Includes the solutions notebook, also copies chapter-level helpers (e.g.
    `fundamentals_utils.py`) if not yet present, and rewrites ARENA's setup calls.
    Refuses to overwrite an existing section so your work is never clobbered.
    """
    src_chapter = upstream / chapter / "exercises"
    src = src_chapter / part
    if not src.is_dir():
        raise FileNotFoundError(f"{src} not found")
    dst_chapter = dest / chapter
    dst = dst_chapter / part
    if dst.exists():
        raise FileExistsError(f"{dst} already exists; not overwriting")

    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", ".env"))
    for f in src_chapter.iterdir():
        if f.is_file() and not (dst_chapter / f.name).exists():
            shutil.copy2(f, dst_chapter / f.name)

    for py in [*dst.rglob("*.py"), *dst_chapter.glob("*.py")]:
        text = py.read_text()
        if (new := rewrite_py(text)) != text:
            py.write_text(new)
    for ipynb in dst.rglob("*.ipynb"):
        nb = json.loads(ipynb.read_text())
        ipynb.write_text(json.dumps(rewrite_notebook(nb), indent=1, ensure_ascii=False) + "\n")
    return dst


def main() -> None:
    parser = argparse.ArgumentParser(description="Cherry-pick an ARENA section into arena/.")
    parser.add_argument("chapter", help="e.g. chapter0_fundamentals")
    parser.add_argument("part", help="e.g. part2_cnns")
    args = parser.parse_args()
    print(f"Copied to {pick(args.chapter, args.part)}")


if __name__ == "__main__":
    main()
