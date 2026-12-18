# AI Safety Upskilling

Personal workspace for AI safety upskilling. It starts with [ARENA](https://github.com/ARENA-education/ARENA_materials)
and is meant to grow other tracks (papers, replications, own experiments) as top-level folders next to `arena/`.

## Layout

```
.
├── arena/                  # ARENA exercises I'm working through (cherry-picked, my solutions)
│   ├── README.md           # progress tracker + how to cherry-pick a new section
│   ├── chapter0_fundamentals/  # one folder per chapter, one subfolder per section
│   ├── chapter1_transformer_interp/
│   ├── chapter2_rl/
│   └── chapter3_llm_evals/
├── src/
│   ├── aisafety/           # reusable code shared across tracks (typed, linted, tested)
│   └── tests/              # tests for src/aisafety
├── ARENA_materials/        # upstream ARENA clone: read-only reference, git-ignored
├── install.sh              # one-shot setup (see below)
├── pyproject.toml          # one uv project for the whole repo
└── .pre-commit-config.yaml
```

Rules of thumb:
- **`arena/`** (and future track folders) hold exploratory, notebook-style work. Linted with ruff but not type-checked.
- **`src/aisafety/`** holds code worth reusing across tracks. Strict mypy plus tests.
- **`ARENA_materials/`** is never edited. Copy what you need into `arena/`.

## Setup

```bash
./install.sh
```

The script is safe to re-run. It:
1. runs `uv sync --all-extras`. That installs the Python deps, including `arena-lib` (ARENA's shared helpers) from
   GitHub at the commit pinned in `pyproject.toml`. Extras are per ARENA chapter (`fundamentals`, `interp`, `rl`,
   `evals`).
2. installs the pre-commit hooks.
3. clones `ARENA_materials/` (git-ignored) and checks out that same commit.
4. creates `.env` from `.env.example`. Put API keys there (chapter 3 needs `OPENROUTER_API_KEY`).

To move to a newer ARENA version, bump the commit in `pyproject.toml` and re-run `./install.sh`.

Use the `.venv` as the Jupyter kernel (VS Code: select `.venv/bin/python`).

## Checks

```bash
uv run pre-commit run --all-files
uv run pytest
```
