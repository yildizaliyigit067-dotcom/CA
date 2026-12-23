"""Square-area death experiment (Section 7.7).

Independent, Gaussian (sigma=2) and 4x4 square-area death on a 60x60 torus,
p0=0.35, mu=0.005, T=3000, 40 runs per model.  Runs with the same number share
the same starting grid.  Re-written after the original script was lost.

    python analysis/square_experiment.py
"""
import csv
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import ca_engine as E

L, P0, MU, T, M, SIGMA = 60, 0.35, 0.005, 3000, 40, 2.0
MODELS = ("independent", "clustered", "square")
# a cell is covered by 16 squares; 1-(1-s)**16 = MU
S = 1.0 - (1.0 - MU) ** (1.0 / 16)
OUT = Path(__file__).resolve().parents[1] / "results" / "square_runs.csv"


def square_mask(rng):
    start = rng.random((L, L)) < S
    mask = np.zeros_like(start)
    for di in range(4):
        for dj in range(4):
            mask |= np.roll(start, (di, dj), axis=(0, 1))
    return mask


def one(job):
    model, rep = job
    g = E.random_grid((L, L), P0, E.seed_for(77, rep, 0))
    init_density = float(g.mean())
    rng = E.seed_for(77, rep, 1 + MODELS.index(model))
    gen = None if model == "square" else E.MaskGenerator((L, L), MU, model, SIGMA)
    exposed = killed = 0
    tau = -1
    for t in range(1, T + 1):
        g = E.life_step(g)
        mask = square_mask(rng) if gen is None else gen(rng)
        exposed += int(g.sum())
        killed += int(g[mask].sum())
        g[mask] = 0
        if not g.any():
            tau = t
            break
    return dict(model=model, rep=rep, initial_density=init_density, tau=tau,
                extinct=int(tau >= 0), alive_exposed=exposed, killed=killed)


if __name__ == "__main__":
    with Pool() as pool:
        rows = pool.map(one, [(m, r) for m in MODELS for r in range(M)])
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    for m in MODELS:
        x = [r for r in rows if r["model"] == m]
        times = np.median([r["tau"] if r["tau"] >= 0 else np.inf for r in x])
        rate = sum(r["killed"] for r in x) / sum(r["alive_exposed"] for r in x)
        print(f"{m:12s} died {sum(r['extinct'] for r in x)}/{M}  "
              f"median {times}  death rate {100 * rate:.3f}%")
