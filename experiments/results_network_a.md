# Network A -- four wirings, one-step NMSE (ground-truth parents)

6 nodes x 2 channels, sine-map family `x' = 1.8 sin(pi x) + 0.15 y + G + eps`,
`T = 3000`, burn-in 500, noise 0.005, reservoir `n = 200`, `rho = 0.5`,
sparsity 10%, projection `K = 40`.
Readout fitted on the first 70% of the record only; the ridge penalty is
chosen per arm on a 20% validation block carved out of that segment; the
last 30% is scored and never enters the fit or the normalisation.
Parents are the true in-edges of the generative model; no detection step.

## Table A.1 -- per-node NMSE, data seed 777 (mean of 5 reservoir seeds)

| node | class | PLAIN | CRC | CRCQ | PAR | best |
|---|---|---|---|---|---|---|
| 1 diffusion | separable | 0.313 | 0.281 | 0.282 | 0.312 | 0.281 |
| 2 mixed | interacting | 0.439 | 0.424 | 0.314 | 0.334 | 0.314 |
| 3 product | interacting | 0.327 | 0.351 | 0.219 | 0.224 | 0.219 |
| 4 separable | separable | 0.324 | 0.253 | 0.266 | 0.319 | 0.253 |
| 5 isolated | none | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 |
| 6 driver | none | 0.043 | 0.043 | 0.043 | 0.043 | 0.043 |

## Per-seed standard deviation (5 reservoir seeds)

| node | PLAIN | CRC | CRCQ | PAR |
|---|---|---|---|---|
| 1 diffusion | 0.017 | 0.014 | 0.014 | 0.002 |
| 2 mixed | 0.002 | 0.001 | 0.003 | 0.005 |
| 3 product | 0.005 | 0.008 | 0.005 | 0.002 |
| 4 separable | 0.022 | 0.024 | 0.035 | 0.003 |
| 5 isolated | 0.006 | 0.006 | 0.006 | 0.006 |
| 6 driver | 0.007 | 0.007 | 0.007 | 0.007 |

## Derived statistics used in the text

- separable nodes [1, 4]: CRCQ - CRC = +0.1%, +4.9%
- interacting nodes [2, 3]: CRCQ gain over CRC = 25.9%, 37.6%
- PAR vs CRC: node 1 +10.7%, node 2 -21.2%, node 3 -36.3%, node 4 +25.7%, node 5 +0.0%, node 6 +0.0%
- PLAIN vs CRC on coupled nodes: node 1 +11.2%, node 2 +3.5%, node 3 -7.0%, node 4 +27.6%

## Cross-seed stability

- data seed 777: means PLAIN 0.249 / CRC 0.234 / CRCQ 0.196 / PAR 0.214; separability gap (CRCQ-CRC) +0.1%/+4.9%; interaction gain 25.9%/37.6%
- data seed 101: means PLAIN 0.259 / CRC 0.241 / CRCQ 0.201 / PAR 0.218; separability gap (CRCQ-CRC) +1.0%/+3.3%; interaction gain 26.1%/40.6%
- data seed 202: means PLAIN 0.256 / CRC 0.242 / CRCQ 0.201 / PAR 0.214; separability gap (CRCQ-CRC) +0.3%/+3.5%; interaction gain 23.9%/41.4%
