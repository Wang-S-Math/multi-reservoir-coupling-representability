# -*- coding: utf-8 -*-
"""
exp_b3_blocks.py -- is the CRC/CRCQ gap on a separable node a tie?

Appendix B.3. The training window is fixed (first 2000 samples of network A,
data seed 777), the in-neighbourhoods are the true ones, the five reservoir
seeds of Table 3 are reused, and the error is scored on six disjoint
600-sample test blocks with the same two readouts. The script also reports
how much of the product block's variance already lies in the linear CRC span,
which is the redundancy that shrinks the effective q of Proposition 3c.

Usage: python exp_b3_blocks.py [data seed]
"""
import sys
import numpy as np
import rc_lib as L
import networks as NT

NTR = 2000
NBLK = 600
NOFF = 6
T_eff = NTR + NOFF * NBLK + L.WASH + 1
TRUE_IN = {0: [1], 2: [5], 3: [2]}
NAMES = {0: "node 1 separable linear", 2: "node 3 product", 3: "node 4 separable tanh"}
OUT = "results_b3_blocks.md"


def fit_nmse(Xtr, ytr, Xte, yte, lam=L.LAM):
    xm, ym = Xtr.mean(0), ytr.mean()
    W = np.linalg.solve((Xtr - xm).T @ (Xtr - xm) + lam * np.eye(Xtr.shape[1]),
                        (Xtr - xm).T @ (ytr - ym))
    pred = (Xte - xm) @ W + ym
    return float(np.mean((pred - yte) ** 2) / np.mean((yte - yte.mean()) ** 2))


def main(ds=777):
    X, Y = NT.network_a(ds) if T_eff == L.T else (None, None)
    # regenerate with the longer record so the first T samples are identical
    X, Y = L.sine_map(NT.NN_A, NT.coupling_A, ds, T=T_eff, BURN=L.BURN)
    sig = L.standardize(X, Y)
    out = {i: {a: np.zeros((len(L.SEEDS5), NOFF)) for a in ("CRC", "CRCQ")}
           for i in TRUE_IN}
    redund = {i: [] for i in TRUE_IN}
    for si, sd in enumerate(L.SEEDS5):
        own = {}
        for i in range(NT.NN_A):
            W = L.make_res(1000 + i + 7 * sd)
            r = np.random.default_rng(2000 + i + 7 * sd)
            B = r.uniform(-1, 1, (L.N, 2))
            bias = r.uniform(-0.5, 0.5, L.N)
            own[i] = L.run_res(W, B, bias, sig[i], T=T_eff)
        P = np.random.default_rng(9000 + sd).uniform(-1, 1, (L.N, L.K)) / np.sqrt(L.K)
        for i, nb in TRUE_IN.items():
            tgt = sig[i][1 + L.WASH:]
            for b in range(NOFF):
                a0 = NTR + b * NBLK
                tr = slice(0, NTR); te = slice(a0, a0 + NBLK)
                Xtr = np.hstack([own[i][tr]] + [own[j][tr] for j in nb])
                Xte = np.hstack([own[i][te]] + [own[j][te] for j in nb])
                out[i]["CRC"][si, b] = fit_nmse(Xtr, tgt[tr], Xte, tgt[te])
                Ztr = np.hstack([(own[i][tr] @ P) * (own[j][tr] @ P) for j in nb])
                Zte = np.hstack([(own[i][te] @ P) * (own[j][te] @ P) for j in nb])
                out[i]["CRCQ"][si, b] = fit_nmse(np.hstack([Xtr, Ztr]), tgt[tr],
                                                 np.hstack([Xte, Zte]), tgt[te])
            Xc = np.hstack([own[i][:NTR]] + [own[j][:NTR] for j in nb])
            Z = np.hstack([(own[i][:NTR] @ P) * (own[j][:NTR] @ P) for j in nb])
            Xm, Zm = Xc - Xc.mean(0), Z - Z.mean(0)
            beta = np.linalg.lstsq(Xm, Zm, rcond=None)[0]
            resid = Zm - Xm @ beta
            redund[i].append(1.0 - float((resid ** 2).sum() / (Zm ** 2).sum()))

    LINES = []; A = LINES.append
    A("# Network A -- CRC/CRCQ gap over six disjoint test blocks\n")
    A("Training window: samples 0--%d. Test blocks: six disjoint blocks of %d.\n" %
      (NTR, NBLK))
    A("## CRCQ - CRC, in percent, per block\n")
    hdr = ["node (class)"] + ["b%d" % b for b in range(NOFF)] + ["redundancy"]
    rows = []
    for i in sorted(TRUE_IN):
        r = [NAMES[i]]
        for b in range(NOFF):
            c = out[i]["CRC"][:, b].mean(); q = out[i]["CRCQ"][:, b].mean()
            r.append("%+.1f" % (100 * (q / c - 1)))
        r.append("%.0f\\%%" % (100 * np.mean(redund[i])))
        rows.append(r)
    A(L.md_table(hdr, rows))
    A("")
    A("## Absolute NMSE per block (mean of five reservoir seeds)\n")
    rows = []
    for i in sorted(TRUE_IN):
        for a in ("CRC", "CRCQ"):
            rows.append([NAMES[i], a] + ["%.4f" % out[i][a][:, b].mean() for b in range(NOFF)])
    A(L.md_table(["node", "wiring"] + ["b%d" % b for b in range(NOFF)], rows))
    txt = "\n".join(LINES)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 777)
