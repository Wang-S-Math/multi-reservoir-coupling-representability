# Network B -- eight dimensions, four wirings and one reference

Same-family dynamics (2 channels per dimension), `T = 3000`, `n = 200` per pool,
five reservoir seeds. SHARED = one pool fed with all 16 channels.

## Table B.1 -- per-dimension NMSE, data seed 777

| dim | class | PLAIN | CRC | CRCQ | PAR | SHARED |
|---|---|---|---|---|---|---|
| 1 product ring | interacting | 0.363 | 0.384 | 0.285 | 0.285 | 0.411 |
| 2 product ring | interacting | 0.370 | 0.392 | 0.270 | 0.287 | 0.443 |
| 3 product ring | interacting | 0.355 | 0.371 | 0.260 | 0.260 | 0.400 |
| 4 separable | separable | 0.324 | 0.258 | 0.258 | 0.351 | 0.405 |
| 5 diffusion | separable | 0.319 | 0.288 | 0.288 | 0.340 | 0.418 |
| 6 product pair | interacting | 0.308 | 0.310 | 0.220 | 0.238 | 0.398 |
| 7 product pair | interacting | 0.337 | 0.333 | 0.236 | 0.255 | 0.424 |
| 8 isolated | none | 0.063 | 0.063 | 0.063 | 0.063 | 0.304 |
| **mean** |  | **0.305** | **0.300** | **0.235** | **0.260** | **0.400** |

## Per-seed standard deviation (reservoir seeds)

| dim | PLAIN | CRC | CRCQ | PAR | SHARED |
|---|---|---|---|---|---|
| 1 product ring | 0.021 | 0.012 | 0.009 | 0.004 | 0.014 |
| 2 product ring | 0.009 | 0.020 | 0.013 | 0.002 | 0.007 |
| 3 product ring | 0.003 | 0.004 | 0.005 | 0.007 | 0.004 |
| 4 separable | 0.025 | 0.023 | 0.025 | 0.004 | 0.001 |
| 5 diffusion | 0.013 | 0.014 | 0.014 | 0.005 | 0.002 |
| 6 product pair | 0.006 | 0.008 | 0.009 | 0.005 | 0.007 |
| 7 product pair | 0.012 | 0.012 | 0.012 | 0.004 | 0.006 |
| 8 isolated | 0.006 | 0.006 | 0.006 | 0.006 | 0.002 |

## Derived statistics used in the text

- CRCQ vs CRC, ring dims [1, 2, 3]: 25.7%, 31.1%, 30.0%
- CRCQ vs PAR, ring dims: 0.28 vs 0.29 (factor 1.00), 0.27 vs 0.29 (factor 1.06), 0.26 vs 0.26 (factor 1.00)
- rank of CRCQ per dimension: dim 1: best, dim 2: best, dim 3: +0.000 behind PAR, dim 4: +0.000 behind CRC, dim 5: +0.000 behind CRC, dim 6: best, dim 7: best, dim 8: best
- separable dims ordering (error): dim 4: 0.324/0.258/0.258/0.351, dim 5: 0.319/0.288/0.288/0.340

## Cross-seed stability

- data seed 777: means PLAIN 0.305 / CRC 0.300 / CRCQ 0.235 / PAR 0.260 / SHARED 0.400
- data seed 101: means PLAIN 0.290 / CRC 0.286 / CRCQ 0.219 / PAR 0.237 / SHARED 0.378
- data seed 202: means PLAIN 0.302 / CRC 0.297 / CRCQ 0.229 / PAR 0.251 / SHARED 0.392
