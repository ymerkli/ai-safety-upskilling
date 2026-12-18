# ARENA

My work through [ARENA](https://github.com/ARENA-education/ARENA_materials). I copy only the sections I do from the
git-ignored `../ARENA_materials` clone.

## Layout

ARENA's `<chapter>/exercises/<part>/` is flattened to `arena/<chapter>/<part>/`:

```
arena/chapter0_fundamentals/
├── fundamentals_utils.py     # chapter-level helpers, copied along with the first section
└── part2_cnns/
    ├── 0.2_CNNs_&_ResNets_exercises.ipynb   # my working copy, where I fill in the exercises
    ├── 0.2_CNNs_&_ResNets_solutions.ipynb   # reference solutions (with outputs)
    ├── tests.py, utils.py, solutions.py  # copied as-is: the notebook's tests import solutions.py
    └── (data files, e.g. resnet_inputs/)
```

## Cherry-picking a section

```bash
uv run arena-pick chapter0_fundamentals part2_cnns
```

This copies the section from `../ARENA_materials` (including the solutions notebook), copies any chapter-level helpers
(e.g. `fundamentals_utils.py`), and rewrites ARENA's setup calls. It never overwrites an existing section.

The setup rewrite matters: ARENA's `arena_lib.setup("0.2")` downloads the whole chapter into the current directory
when it doesn't find a full ARENA clone. It becomes:

```python
from aisafety.arena import setup

exercises_dir, section_dir = setup()  # setup(__file__) in .py files
```

This puts the chapter folder on `sys.path`, so `import part2_cnns.tests as tests` keeps working.
`arena_lib` itself (e.g. `arena_lib.plot`) is installed as a dependency, pinned in `pyproject.toml`.

If a section needs new packages, add them to that chapter's extra in `pyproject.toml`. Look up the version in
`ARENA_materials/requirements.txt`, or check which packages a section imports in
`ARENA_materials/arena_lib/day_packages.generated.json`.

Local changes to copied ARENA code:
- `chapter2_rl/part4_rlhf/liger.py`: copied from `part42_rlvr/` (2.4.2, not picked), which RLHF imports for optional
  fused kernels.
- `chapter3_llm_evals/part2_dataset_generation/solutions.py`: fixed an upstream `NameError` on import
  (`FEWSHOT_EXAMPLES` used as a default argument but only defined under `if MAIN:`). Without the fix, `tests.py`
  fails.

## Progress

The sections picked follow a community post assessing which ARENA days are worth doing (TODO: add link), written
against an older ARENA version; the day numbers below are mapped to the current folders.

Status: ⬜ todo · 🟡 in progress · ✅ done · ⏭️ skip

| Section | Folder | Status | Advice |
|---|---|---|---|
| 0.0 Prerequisites | `chapter0_fundamentals/part0_prereqs` | ⬜ | >1 day; don't over-invest, move on once comfortable |
| 0.2 CNNs & ResNets | `chapter0_fundamentals/part2_cnns` | ⬜ | Very important, do fully |
| 0.3 Optimization | `chapter0_fundamentals/part3_optimization` | ⬜ | Optimizers optional; do wandb (peek at solutions freely); skip distributed training |
| 1.1 Transformer from Scratch | `chapter1_transformer_interp/part1_transformer_from_scratch` | ⬜ | Very important; later sampling methods optional |
| 1.2 Intro to Mech Interp | `chapter1_transformer_interp/part2_intro_to_mech_interp` | ⬜ | Worth doing fully (more than a day) |
| 2.1 Intro to RL | `chapter2_rl/part1_intro_to_rl` | ⬜ | Conceptually very important, do fully |
| 2.2.1 DQN | `chapter2_rl/part21_dqn` | ⬜ | Recommended; Q-update relates to the critic in PPO |
| 2.3 PPO | `chapter2_rl/part3_ppo` | ⬜ | At least the "Whirlwind tour of PPO"; rest optional |
| 2.4.1 RLHF | `chapter2_rl/part4_rlhf` | ⬜ | Do fully (policy optimisation stage: PPO + KL penalty) |
| 3.1 Intro to Evals | `chapter3_llm_evals/part1_intro_to_evals` | ⬜ | API calls + alignment faking; skim threat modelling |
| 3.2 Dataset Generation | `chapter3_llm_evals/part2_dataset_generation` | ⬜ | First section is great prompt-engineering practice |
| 3.3 Running Evals with Inspect | `chapter3_llm_evals/part3_running_evals_with_inspect` | ⬜ | Very useful, do it |
| 3.4 LLM Agents | `chapter3_llm_evals/part4_llm_agents` | ⬜ | Fuzzy exercises; peek at solutions more; ~2 days |

Optional, not picked yet (`uv run arena-pick ...` when wanted): 0.1 Ray Tracing (skippable after 0.0), 0.4 Backprop, 0.5 VAEs/GANs, 1.3–1.5 (e.g. toy models
of superposition, OthelloGPT), 2.2.2 VPG, 2.4.2+ (RLVR, RLAIF, reward models/DPO), 3.5 AI control, chapter 4
(alignment science).
