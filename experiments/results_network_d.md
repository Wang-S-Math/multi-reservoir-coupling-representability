# Network D -- six coupled Rossler oscillators, one-step flow-map NMSE

RK4 at 0.01, recorded every 100 steps (DT=1.0), T=3000, burn-in 1000.
Coupling: 2.0(x2-x1) on node 1, 2.5 tanh(2 x_i x_6) on nodes 2-3,
1.5 tanh(0.6 x_3) on node 4; nodes 5 and 6 uncoupled.
Target = node state one sampling interval ahead (flow map of Eq. (1)).

## Table D.1 -- per-node NMSE, data seed 777 (mean of 5 reservoir seeds)

| node | class | PLAIN | CRC | CRCQ | PAR |
|---|---|---|---|---|---|
| 1 diffusion | separable | 0.0606 | 0.0483 | 0.0481 | 0.0740 |
| 2 product | interacting | 0.0674 | 0.0653 | 0.0567 | 0.0825 |
| 3 product | interacting | 0.0166 | 0.0069 | 0.0053 | 0.0110 |
| 4 separable | separable | 0.0798 | 0.0767 | 0.0748 | 0.1693 |
| 5 isolated | none | 0.0009 | 0.0009 | 0.0009 | 0.0009 |
| 6 driver | none | 0.0011 | 0.0011 | 0.0011 | 0.0011 |

## Per-seed std (data seed 777)

| node | PLAIN | CRC | CRCQ | PAR |
|---|---|---|---|---|
| 1 diffusion | 0.0025 | 0.0022 | 0.0023 | 0.0062 |
| 2 product | 0.0018 | 0.0021 | 0.0033 | 0.0039 |
| 3 product | 0.0005 | 0.0004 | 0.0005 | 0.0005 |
| 4 separable | 0.0016 | 0.0016 | 0.0018 | 0.0056 |
| 5 isolated | 0.0001 | 0.0001 | 0.0001 | 0.0001 |
| 6 driver | 0.0001 | 0.0001 | 0.0001 | 0.0001 |

## Paired contrasts (data seed 777, 5 realisations, 20k bootstrap)

| node | contrast | change | 95% interval |
|---|---|---|---|
| 1 diffusion | CRC->CRCQ | -0.3% | [-3.8, 4.1] |
| 1 diffusion | PLAIN->CRC | -20.3% | [-22.8, -17.7] |
| 1 diffusion | CRC->PAR | 53.8% | [38.8, 70.1] |
| 2 product | CRC->CRCQ | -13.2% | [-15.7, -10.7] |
| 2 product | PLAIN->CRC | -3.1% | [-5.2, -1.0] |
| 2 product | CRC->PAR | 26.5% | [19.7, 30.4] |
| 3 product | CRC->CRCQ | -22.6% | [-26.9, -17.8] |
| 3 product | PLAIN->CRC | -58.6% | [-61.2, -56.0] |
| 3 product | CRC->PAR | 60.4% | [47.8, 71.5] |
| 4 separable | CRC->CRCQ | -2.4% | [-4.3, -0.5] |
| 4 separable | PLAIN->CRC | -3.9% | [-5.0, -2.8] |
| 4 separable | CRC->PAR | 120.9% | [115.4, 131.0] |
| 5 isolated | CRC->CRCQ | 0.0% | [0.0, 0.0] |
| 5 isolated | PLAIN->CRC | 0.0% | [0.0, 0.0] |
| 5 isolated | CRC->PAR | 0.0% | [0.0, 0.0] |
| 6 driver | CRC->CRCQ | 0.0% | [0.0, 0.0] |
| 6 driver | PLAIN->CRC | 0.0% | [0.0, 0.0] |
| 6 driver | CRC->PAR | 0.0% | [0.0, 0.0] |

## Across data seeds

| seed | n2 PLAIN | n2 CRC | n2 CRCQ | n2 PAR |
|---|---|---|---|---|
| 777 | 0.0674 | 0.0653 | 0.0567 | 0.0825 |
| 101 | 0.0574 | 0.0531 | 0.0444 | 0.0686 |
| 202 | 0.0570 | 0.0548 | 0.0463 | 0.0690 |

