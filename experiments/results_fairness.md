# Fairness controls (data seed 777, five reservoir seeds)

## C1. Placebo arm: CRC plus a segment-shifted product block (r205 rerun)

Same column count q = K x d_nbr and same block distribution as CRCQ.
The fit/validation/test segments are split first; inside each segment
every neighbour block is circularly shifted by a random amount between
one quarter and three quarters of the segment length, all K columns of
a block sharing the shift. No rows cross the fit/evaluation boundary;
the shift preserves the within-block joint distribution and the feature
autocorrelation while destroying synchrony with the target. If the
CRCQ margin over CRC were a parameter-count effect, this control would
reproduce it. (Superseded: the earlier variant permuted the full record
before the temporal split, which mixed feature rows across segments.)

| node | class | PLAIN | CRC | CRCQ | PLACEBO | PAR |
|---|---|---|---|---|---|---|
| 1 diffusion | separable | 0.313 | 0.281 | 0.282 | 0.288 | 0.312 |
| 2 mixed | interacting | 0.439 | 0.424 | 0.314 | 0.437 | 0.334 |
| 3 product | interacting | 0.327 | 0.351 | 0.219 | 0.360 | 0.224 |
| 4 separable | separable | 0.324 | 0.253 | 0.266 | 0.257 | 0.319 |
| 5 isolated | none | 0.051 | 0.051 | 0.051 | 0.051 | 0.051 |
| 6 driver | none | 0.043 | 0.043 | 0.043 | 0.043 | 0.043 |

- interacting nodes [2, 3]: CRCQ - CRC = -25.9%, -37.6%; PLACEBO - CRC = +2.9%, +2.3%
- separable nodes [1, 4]: CRCQ - CRC = +0.1%, +4.9%; PLACEBO - CRC = +2.3%, +1.5%

## C2. Sensitivity to K (network A)

| K | mean CRC | mean CRCQ | CRCQ-CRC interacting | CRCQ-CRC separable | extra columns (avg node) |
|---|---|---|---|---|---|
| 10 | 0.234 | 0.199 | -27.1% | -0.2% | 12 |
| 20 | 0.234 | 0.196 | -30.1% | +0.2% | 25 |
| 40 | 0.234 | 0.196 | -31.8% | +2.5% | 50 |
| 80 | 0.234 | 0.197 | -32.3% | +4.8% | 100 |
| 160 | 0.234 | 0.196 | -33.7% | +5.2% | 200 |

## C3. Budget-matched SHARED (network B)

One pool fed with all sixteen channels: n = 200 (as in Table 4) against
n = 1600 = 8 x 200, the total budget of the per-dimension arms.

| dim | SHARED n=200 | SHARED n=1600 |
|---|---|---|
| 1 product ring | 0.411 | 0.387 |
| 2 product ring | 0.443 | 0.422 |
| 3 product ring | 0.400 | 0.365 |
| 4 separable | 0.405 | 0.396 |
| 5 diffusion | 0.418 | 0.411 |
| 6 product pair | 0.398 | 0.363 |
| 7 product pair | 0.424 | 0.393 |
| 8 isolated | 0.304 | 0.297 |
| **mean** | 0.400 | 0.379 |

