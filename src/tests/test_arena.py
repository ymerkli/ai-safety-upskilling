import json
import sys
from pathlib import Path

import pytest

from aisafety.arena import find_chapter_dir, pick, rewrite_notebook, rewrite_py, setup


def test_setup_adds_chapter_dir(tmp_path: Path) -> None:
    part = tmp_path / "arena" / "chapter0_fundamentals" / "part1_ray_tracing"
    part.mkdir(parents=True)
    (part / "solutions.py").touch()
    for start in (part, part / "solutions.py"):
        chapter_dir, section_dir = setup(start)
        assert chapter_dir == part.parent.resolve()
        assert section_dir == part.resolve()
        assert str(chapter_dir) in sys.path
        sys.path.remove(str(chapter_dir))


def test_find_chapter_dir_fails_outside_arena(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        find_chapter_dir(tmp_path)


def test_rewrite_py() -> None:
    src = 'import arena_lib\n\nexercises_dir, section_dir = arena_lib.setup("0.1")\n'
    out = rewrite_py(src)
    assert "arena_lib.setup" not in out
    assert "exercises_dir, section_dir = setup(__file__)" in out
    assert "from aisafety.arena import setup" in out


def test_rewrite_notebook() -> None:
    nb = {
        "cells": [
            {"cell_type": "code", "source": ['if find_spec("arena_lib") is None:\n', "  pass"]},
            {
                "cell_type": "code",
                "source": ['exercises_dir, section_dir = arena_lib.setup("0.1")'],
            },
            {"cell_type": "markdown", "source": ["arena_lib.setup"], "execution_count": None},
        ]
    }
    cells = rewrite_notebook(nb)["cells"]
    assert len(cells) == 2
    assert "setup()" in "".join(cells[0]["source"])
    assert cells[1] == {"cell_type": "markdown", "source": ["arena_lib.setup"]}


def test_pick(tmp_path: Path) -> None:
    upstream = tmp_path / "up"
    part = upstream / "chapter0_x" / "exercises" / "part1_y"
    part.mkdir(parents=True)
    (part.parent / "x_utils.py").write_text("")
    (part / "solutions.py").write_text('exercises_dir, section_dir = arena_lib.setup("0.1")\n')
    (part / "0.1_Y_solutions.ipynb").write_text(json.dumps({"cells": []}))
    (part / "0.1_Y_exercises.ipynb").write_text(json.dumps({"cells": []}))
    dest = tmp_path / "arena"

    dst = pick("chapter0_x", "part1_y", upstream=upstream, dest=dest)

    assert sorted(f.name for f in dst.iterdir()) == [
        "0.1_Y_exercises.ipynb",
        "0.1_Y_solutions.ipynb",
        "solutions.py",
    ]
    assert (dest / "chapter0_x" / "x_utils.py").exists()
    assert "setup(__file__)" in (dst / "solutions.py").read_text()
    with pytest.raises(FileExistsError):
        pick("chapter0_x", "part1_y", upstream=upstream, dest=dest)
