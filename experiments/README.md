# Four-wiring suite

Everything in Section 5 of the manuscript is produced here. The suite exists to make one point reproducible: with the coupling class of
every node known by construction, the four wirings are trained on the same data
and compared.

## Design

| item | choice |
|---|---|
| wirings | `PLAIN`, `CRC`, `CRCQ` (Eq. 4, projection width `K = 40`), `PAR` |
| candidate set | the **true parent set** of each node in the generative model |
| pools | `n = 200` neurons, `rho = 0.5`, sparsity 10% |
| readout | fitted on the first 70% only; ridge penalty chosen per arm on a 20% validation
block carved out of that segment, grid = 1e-8..1e1 times the mean Gram diagonal |
| metric | last 30%, z-scored by training-segment moments; NMSE = test MSE in
training-set variance units (out of sample) |
| horizon | first passage of the per-node error curve **averaged over all windows and seeds** (horizon of the averaged curve, not an average of horizons) |
| seeds | data 777 / 101 / 202; reservoirs 11, 22, 33, 44, 55 (horizon: 11, 22, 33) |

No edge detection, no interaction test, no architecture selection, no fusion arm.
Those were removed with the diagnostic chapter of the earlier draft; the numbers
registered here are the ones the present manuscript quotes.

A node with an empty candidate set gives the same pool to all four wirings, so
the four columns coincide there exactly. When the candidate set deliberately
contains a non-parent, that is the control in `exp_fp.py`, not a default.

## Scripts

| script | output | manuscript |
|---|---|---|
| `exp_a.py` | network A, 6 nodes | Table 4, §5.2 |
| `exp_b.py` | network B, 8 dimensions + SHARED | Table 5, §5.3 |
| `exp_c.py` | network C, 11 in-class nodes | Table 6, §5.4 |
| `exp_aprime.py` | network A', free-running horizon (3 min) | Table 7, §5.5 |
| `exp_d.py` | network D, 6-node continuous-time Rössler ring | Table 8, §5.6 |
| `exp_fp.py` | controlled false-positive candidate set | §5.2 |
| `exp_b3_blocks.py` | CRC/CRCQ gap on six disjoint blocks | not used in the present text |
| `exp_fair.py` | parameter-matched placebo, K sweep, budget-matched global pool | §5.2, §5.3 |
| `lyapunov.py` | largest Lyapunov exponent of A, B, C on the noise-free map | §5.1 |
| `lyapunov_d.py` | the same for the 18-dimensional network D ring | §5.1, §5.6 |
| `run_all.py` | driver | writes `results_all.md` |

`lyapunov.py` is a diagnostic, not a table: it renormalises one tangent vector on
the noise-free map (central differences) and returns `+1.16 / +1.04 / +1.22` for
networks A / B / C, the exponents quoted in §5.1; network A' has no positive
exponent. `lyapunov_d.py` renormalises the full tangent basis of the coupled
18-dimensional flow and returns `+0.109` for network D, the value quoted in
§5.1 and §5.6. The delay of node 10 is carried in the state, so the tangent space is
`2*NN + 2`.

## Running

```
python run_all.py                  # everything
python run_all.py --seeds 777      # one data seed
python run_all.py --skip-horizon   # skip the 4-minute closed-loop run
```

`rc_lib.py` holds the harness (generators, reservoir, readout, the four feature
maps); `networks.py` holds the three one-step testbeds and the closed-loop port,
each with its ground-truth parent set.
