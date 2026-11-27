# Network C -- coupling-type library, eleven in-class nodes

Eleven nodes, one coupling functional per node, all instantaneous
couplings of the form of Eq. (1). `T = 3000`, `n = 200` per pool, five
reservoir seeds, ground-truth parents.

## Table C.1 -- per-node NMSE, data seed 777

| node | coupling form | class | PLAIN | CRC | CRCQ | PAR | best |
|---|---|---|---|---|---|---|---|
| 1 | $0.3(x_2-x_1)$ | separable | 0.229 | 0.217 | 0.217 | 0.324 | 0.217 |
| 2 | $0.25x_1$ | separable | 0.228 | 0.225 | 0.221 | 0.389 | 0.221 |
| 3 | $0.7\tanh(2x_4)$ | separable | 0.364 | 0.266 | 0.268 | 0.378 | 0.266 |
| 4 | $0.6\sin(1.5x_3)$ | separable | 0.290 | 0.268 | 0.269 | 0.411 | 0.268 |
| 5 | $0.9\tanh(1.5x_5x_6)$ | interacting | 0.334 | 0.362 | 0.240 | 0.288 | 0.240 |
| 6 | $0.5\tanh(2x_7x_8)$ | neighbour pair | 0.270 | 0.326 | 0.337 | 0.456 | 0.270 |
| 7 | $0.35x_8/(1+|x_6|)$ | neighbour pair | 0.173 | 0.197 | 0.198 | 0.366 | 0.173 |
| 8 | $0.3x_9^2$ | separable | 0.235 | 0.192 | 0.196 | 0.370 | 0.192 |
| 9 | none | none | 0.046 | 0.046 | 0.046 | 0.046 | 0.046 |
| 10 | $0.22x_{11}x_{10}x_2$ | joint | 0.352 | 0.415 | 0.433 | 0.403 | 0.352 |
| 11 | none | none | 0.037 | 0.037 | 0.037 | 0.037 | 0.037 |

## Per-seed standard deviation

| node | PLAIN | CRC | CRCQ | PAR |
|---|---|---|---|---|
| 1 | 0.013 | 0.012 | 0.012 | 0.006 |
| 2 | 0.016 | 0.019 | 0.019 | 0.003 |
| 3 | 0.030 | 0.030 | 0.031 | 0.004 |
| 4 | 0.033 | 0.046 | 0.046 | 0.003 |
| 5 | 0.003 | 0.005 | 0.007 | 0.005 |
| 6 | 0.024 | 0.029 | 0.030 | 0.005 |
| 7 | 0.028 | 0.042 | 0.037 | 0.004 |
| 8 | 0.024 | 0.019 | 0.019 | 0.004 |
| 9 | 0.009 | 0.009 | 0.009 | 0.009 |
| 10 | 0.018 | 0.024 | 0.015 | 0.003 |
| 11 | 0.007 | 0.007 | 0.007 | 0.007 |

## Bands

- separable [1, 2, 3, 4, 8]: CRCQ - CRC = +0.0%, -1.7%, +0.9%, +0.6%, +1.8%; CRCQ vs PLAIN = +5.3%, +3.3%, +35.9%, +7.7%, +20.2%
- self x neighbour (interacting) [5]: CRCQ gain over CRC = 33.9%
- neighbour pair [6, 7]: CRCQ gain over CRC = -3.4%, -0.8%
- joint (node 10): spread over the four wirings = 0.081 (min 0.352, max 0.433)
- PAR range on coupled nodes: 0.288 -- 0.456
- PAR best on: [9, 11]

## Cross-seed stability

- data seed 777: means PLAIN 0.233 / CRC 0.232 / CRCQ 0.224 / PAR 0.315
- data seed 101: means PLAIN 0.231 / CRC 0.232 / CRCQ 0.224 / PAR 0.311
- data seed 202: means PLAIN 0.229 / CRC 0.225 / CRCQ 0.217 / PAR 0.304
