# Network A -- controlled false-positive control (data seed 777)

Candidate set inflated with two non-parents; the true parent set is
`[1]` for node 1, `[0, 5]` for node 2, and empty for nodes 5 and 6.

## Inflated candidate set vs true candidate set

| node | candidate | PLAIN | CRC | CRCQ | PAR | PLAIN* | CRC* | CRCQ* | PAR* |
|---|---|---|---|---|---|---|---|---|---|
| 6 driver | {2,3} | 0.043 | 0.056 | 0.059 | 0.275 | 0.043 | 0.043 | 0.043 | 0.043 |
| 5 isolated | {2,3} | 0.051 | 0.061 | 0.064 | 0.298 | 0.051 | 0.051 | 0.051 | 0.051 |
| 1 diffusion | {2,3,6} | 0.313 | 0.326 | 0.344 | 0.355 | 0.313 | 0.281 | 0.282 | 0.312 |
| 2 mixed | {1,2,3,6} | 0.439 | 0.425 | 0.312 | 0.352 | 0.439 | 0.424 | 0.314 | 0.334 |

Starred columns are the same node under its true candidate set (Table 3).

## Reading

- 6 driver: with the inflated set CRC +28.8%, CRCQ +35.6%, PAR +533.7% relative to the true set (PAR: 0.275 vs 0.043)
- 5 isolated: with the inflated set CRC +20.1%, CRCQ +24.6%, PAR +483.6% relative to the true set (PAR: 0.298 vs 0.051)
- 1 diffusion: with the inflated set CRC +16.0%, CRCQ +22.0%, PAR +14.0% relative to the true set (PAR: 0.355 vs 0.312)
- 2 mixed: with the inflated set CRC +0.1%, CRCQ -0.6%, PAR +5.1% relative to the true set (PAR: 0.352 vs 0.334)
