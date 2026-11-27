# Functional Representability of Readout and Input Coupling in Multi-Reservoir Dynamical Networks

Source code for the numerical section of the manuscript. Everything in Section 5
(tables 4-8, the controls of sections 5.2-5.3, the Lyapunov diagnostics of section 5.1,
and figures 3-4) is produced here.

The four coupling wirings compared throughout the paper:

| scheme | idea |
|---|---|
| `PLAIN` | one reservoir per node, readout sees only its own reservoir |
| `CRC`   | one reservoir per node, neighbour reservoir states concatenated **linearly at the readout** |
| `CRCQ`  | CRC plus a rank-at-most-`K` random-projected bilinear block `Z_ij = (P'R_i) o (P'R_j)` |
| `PAR`   | one shared reservoir driven by the **concatenated joint input** (input coupling) |

The point of the suite: with the coupling class of every node known by
construction, each architecture's readout space can be checked stratum by
stratum against the Hoeffding--ANOVA decomposition of the data-generating
one-step map.

## Layout

```
experiments/            the four-wiring suite (Section 5)
  rc_lib.py             harness: generators, reservoir, ridge readout, the four feature maps
  networks.py           networks A / A' / B / C / D with ground-truth parent sets
  exp_a.py ... exp_d.py table-generating scripts (tables 4, 5, 6, 8)
  exp_aprime.py         free-running closed-loop horizons (table 7, figure 4)
  exp_fp.py             false-positive candidate-set control (section 5.2)
  exp_b3_blocks.py      block-split diagnostics
  exp_fair.py           parameter-matched placebo, K sweep, budget-matched pool (sections 5.2-5.3)
  lyapunov.py, lyapunov_d.py   largest Lyapunov exponents quoted in section 5.1
  run_all.py            driver for the whole suite
  results_*.json / *.md verified result snapshots quoted in the manuscript
make_figs37.py          figures 2 (ladder), 3 (per-node NMSE), 4 (closed-loop), en|zh
make_fig_crcpar.py      figure 1 (where the nonlinearity acts, CRC vs PAR), en|zh
```

## Requirements

Python 3.10+ with `numpy`, `scipy` (figure 4 phase analysis only), `matplotlib`
(figures only). Experiments themselves need numpy only. Tested on Python 3.13 /
numpy 2.5.

## Reproducing the tables

```bash
cd experiments
python run_all.py                  # everything (the closed-loop run takes a few minutes)
python run_all.py --seeds 777      # one data seed
python run_all.py --skip-horizon   # tables 4-6, 8 and the controls only
```

All randomness is seeded (data seeds 777/101/202; reservoir seeds 11-55), so a
rerun reproduces the manuscript entries exactly. The verified snapshots in
`results_*.json` are the values quoted in the paper.

## Reproducing the figures

Figures consume the result files written by the experiments, so run the
experiments first (`exp_aprime.py` also regenerates the curve CSV used by
figure 4):

```bash
python make_fig_crcpar.py en       # figure 1 (use zh for the Chinese version)
python make_figs37.py en           # figures 2-4
```

Figure 2 (the stratum ladder) additionally ships as TikZ sources in the
manuscript supplement; `make_figs37.py` regenerates the matplotlib version
used in the compiled PDF.

## Design notes

- Candidate sets are the **true parent sets** of the generative model: no edge
  detection, no interaction test, no architecture selection.
- One 200-neuron reservoir per node (`rho = 0.5`, 10% sparsity); ridge penalty
  chosen per arm on a validation block, applied identically across schemes
  (the bilinear columns are centred but not rescaled).
- NMSE pools squared errors across output components and test times in
  training-variance units; horizon is the first passage of the window- and
  seed-averaged free-running curve.

See `experiments/README.md` for the per-script table mapping.
