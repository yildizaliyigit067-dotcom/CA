# Emergent Complexity in Cellular Automata

[English paper](report/CA_EN.pdf) · [Türkçe makale](report/CA_TR.pdf) · [LaTeX, figures and validation files](report/CA_sources.zip)

This is a high-school research project about cellular automata: simple grids of cells that follow simple rules but can still produce complex patterns.

The project was done as a summer project supervised by Prof. Levent Subaşı (Istanbul Technical University). It is still in progress and has **not** been peer reviewed or published. The notebooks were first written in Turkish and translated into English in November 2026. The repository is a fork of `subasilevent/CA`.

## The main question

In Conway's Game of Life, each cell lives or dies depending on its eight neighbours. In this project, an extra rule is added: after every step, each live cell dies at random with probability $\mu$.

The question is:

> If every cell has the same chance of dying, does it matter **where** the deaths happen?

Two cases are compared:

* **Independent deaths:** every cell dies on its own, with probability $\mu$.
* **Clustered deaths:** cells close to each other tend to die together. Each cell still dies with the same probability $\mu$.

## What was found

All results below are for a $60 \times 60$ grid (unless stated otherwise), starting with 35% of cells alive, and watched for up to 3000 steps.

1. **Same chance of death, very different result.** At $\mu = 0.005$, none of 40 runs with independent deaths died out. With clustered deaths, all 40 runs died out (typically after about 840 steps). This was also true for grid sizes from 60 to 200 and for different starting densities.
2. **Actual death rates were close to the target.** Across 33 conditions, the measured rate was within 3% of the target. The number of live cells removed could still differ between runs.
3. **The pattern of deaths mattered.** In a separate experiment, the Fixed-K control marked the same number of sites as the Gaussian model at every step. The control chose those sites at random across the grid. At a death probability of 0.005, all 40 Gaussian runs went extinct, compared with 2 of 40 control runs.
4. **Block repair may help explain the difference.** At a death probability of 0.005, 223 of the 241 patterns counted after 3000 steps under independent deaths were blocks. An isolated 2 × 2 block repairs itself after losing one cell. Clustered deaths are more likely to remove several cells at once, preventing repair.
5. **Grid size mattered.** Larger grids generally took longer to go extinct.

The early weeks (1 to 5) also reproduce known results, for example the Rule 90 formula $N_1(t) = 2^{\mathrm{popcount}(t)}$ and the glider speed of 1/4 cell per step.

## Fixed-K experiment

[Simulation code](analysis/independent_audit.py) · [All 240 runs](results/fixed_k_runs.csv) · [Summary statistics](results/fixed_k_statistics.json)

Each pair started from the same grid. The number of marked sites matched in all 360,000 paired steps. The last two columns count grids that went extinct within 3000 steps.

| Death probability | Gaussian | Fixed-K |
|---|---:|---:|
| 0.005 | 40/40 | 2/40 |
| 0.010 | 40/40 | 16/40 |
| 0.020 | 40/40 | 40/40 |

At 0.020, mean survival through step 3000 was 233.0 steps in the Gaussian model and 1108.7 steps in the control.

To repeat the experiment after installing the dependencies, run `python analysis/independent_audit.py results_replay` from the repository root. Use a new or empty output folder. The script also writes `fixed_k_step_counts.csv.gz`. The original step counts are in `validation/results/` inside the [source archive](report/CA_sources.zip).

## Files

| File or folder | What it contains |
|---|---|
| `01_elementary_CA.ipynb` | Week 1: one-dimensional cellular automata (rules 0, 30, 90, 110) |
| `02_rule_classification.ipynb` | Week 2: all 256 rules and Wolfram's four classes |
| `03_sensitivity.ipynb` | Week 3: how a one-cell change spreads |
| `04_game_of_life.ipynb` | Week 4: Game of Life, still lifes, oscillators and gliders |
| `05_random_initial_conditions.ipynb` | Week 5: random starting grids and averages over many runs |
| `06_stochastic_life.ipynb` | Week 6: random deaths, independent versus clustered |
| `analysis/` | Code for the extra experiments, figures and tests |
| `results/` | Data from all experiments (CSV files) |
| `report/` | English and Turkish papers, LaTeX sources, figures and validation files |
| `AI_NOTES.md` | How AI tools were used in the project |
| `VALIDATION_REPORT.md` | Summary of how the results were checked |
| `CHANGELOG.md` | List of changes made during the November 2026 review |

## How to run it

```bash
git clone https://github.com/yildizaliyigit067-dotcom/CA.git
cd CA
pip install -r requirements.txt
```

Then open any notebook in Jupyter or Google Colab and run it from top to bottom. Each notebook works on its own.

To repeat the extra experiments and make the figures (about 25 minutes):

```bash
python -m pytest analysis/tests -q
python analysis/experiments.py all
python analysis/make_figures.py
```

The experiments use fixed random seeds.

Open in Colab:
[01](https://colab.research.google.com/github/yildizaliyigit067-dotcom/CA/blob/main/01_elementary_CA.ipynb) ·
[02](https://colab.research.google.com/github/yildizaliyigit067-dotcom/CA/blob/main/02_rule_classification.ipynb) ·
[03](https://colab.research.google.com/github/yildizaliyigit067-dotcom/CA/blob/main/03_sensitivity.ipynb) ·
[04](https://colab.research.google.com/github/yildizaliyigit067-dotcom/CA/blob/main/04_game_of_life.ipynb) ·
[05](https://colab.research.google.com/github/yildizaliyigit067-dotcom/CA/blob/main/05_random_initial_conditions.ipynb) ·
[06](https://colab.research.google.com/github/yildizaliyigit067-dotcom/CA/blob/main/06_stochastic_life.ipynb)

## Limitations

* The grids are finite (at most $200 \times 200$) and the runs are finite (at most 3000 steps). For grids still alive at step 3000, the extinction time is unknown.
* Most results use 40 runs per setting, so the percentages have some uncertainty.
* I tested Gaussian clusters and 4 × 4 squares. The Fixed-K comparison used Gaussian clusters with a filter width of 2.
* The literature review was limited. Block repair is one possible explanation for the results.

## Status

* Weeks 1 to 6: finished, translated and checked.
* Report: ready for review by the supervisor.

## Acknowledgments

The weekly assignments and notebook templates were provided by Prof. Levent Subaşı (Istanbul Technical University). AI tools (Claude and ChatGPT) were used as described in `AI_NOTES.md`. The English translation, the extra experiments in `analysis/` and the report were prepared with the help of Claude (Anthropic) in November 2026.
