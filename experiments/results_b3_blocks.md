# Network A -- CRC/CRCQ gap over six disjoint test blocks

Training window: samples 0--2000. Test blocks: six disjoint blocks of 600.

## CRCQ - CRC, in percent, per block

| node (class) | b0 | b1 | b2 | b3 | b4 | b5 | redundancy |
|---|---|---|---|---|---|---|---|
| node 1 separable linear | +1.2 | -0.1 | +1.8 | -0.4 | -1.2 | +2.2 | 67\% |
| node 3 product | -37.2 | -37.7 | -41.3 | -40.4 | -43.1 | -42.1 | 70\% |
| node 4 separable tanh | +2.2 | +1.8 | +1.8 | +2.6 | +2.4 | +1.9 | 64\% |

## Absolute NMSE per block (mean of five reservoir seeds)

| node | wiring | b0 | b1 | b2 | b3 | b4 | b5 |
|---|---|---|---|---|---|---|---|
| node 1 separable linear | CRC | 0.2949 | 0.2957 | 0.3837 | 0.3401 | 0.3064 | 0.3583 |
| node 1 separable linear | CRCQ | 0.2985 | 0.2953 | 0.3905 | 0.3387 | 0.3028 | 0.3662 |
| node 3 product | CRC | 0.4442 | 0.3927 | 0.4025 | 0.4148 | 0.4489 | 0.4237 |
| node 3 product | CRCQ | 0.2790 | 0.2447 | 0.2361 | 0.2474 | 0.2553 | 0.2454 |
| node 4 separable tanh | CRC | 0.2927 | 0.2263 | 0.2398 | 0.2893 | 0.2556 | 0.2967 |
| node 4 separable tanh | CRCQ | 0.2992 | 0.2305 | 0.2442 | 0.2967 | 0.2617 | 0.3023 |
