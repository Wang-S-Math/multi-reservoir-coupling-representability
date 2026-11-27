# Network A' -- free-running horizon H_eff at NMSE 0.1, uncapped

Quasi-periodic rotation with radial return; topology and couplings of
network A. 150 evaluation windows x 3 reservoir seeds; each entry is a
measured first passage (`+` marks a value still censored at HCAP = 6000).

| node | class | PLAIN | CRC | CRCQ | PAR |
|---|---|---|---|---|---|
| 1 diffusion | separable | 13 | 20 | 2045 | 2050 |
| 2 mixed | interacting | 5 | 9 | 481 | 482 |
| 3 product | interacting | 160 | 125 | 227 | 228 |
| 4 separable | separable | 2 | 101 | 161 | 92 |
| 5 isolated | none | 360 | 360 | 360 | 360 |
| 6 driver | none | 284 | 284 | 284 | 284 |
| **mean** |  | **137.3** | **149.8** | **593.0** | **582.7** |

## Ratios

- node 1 (separable): CRC 20, CRCQ 2045, factor 102.2
- node 2 (interacting): CRC 9, CRCQ 481, factor 53.4
- node 3 (interacting): CRC 125, CRCQ 227, factor 1.8
- node 4 (separable): CRC 101, CRCQ 161, factor 1.6
- node 5 (none): CRC 360, CRCQ 360, factor 1.0
- node 6 (none): CRC 284, CRCQ 284, factor 1.0
- network mean: PLAIN 137.3 / CRC 149.8 / CRCQ 593.0 / PAR 582.7
