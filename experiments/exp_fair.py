# -*- coding: utf-8 -*-
"""
exp_fair.py -- fairness controls for the four-wiring comparison.

Three controls, each answering one objection to the comparison:

  C1  Placebo arm (parameter-matched): CRC + a row-permuted copy of the CRCQ
      product block. Same column count, same marginal distribution, zero
      information about the target. If CRCQ's margin over CRC were a mere
      parameter-count effect, the placebo would reproduce it.

  C2  Sensitivity to K: network A, K in {10,20,40,80,160}, gain of CRCQ over
      CRC on the interacting and on the separable nodes.

  C3  Budget-matched SHARED: one pool of n = 1600 fed with all sixteen
      channels of network B (the per-dimension arms use 8 x 200), so the
      degenerate reference is no longer starved for width.

Usage: python exp_fair.py
"""
import sys
import numpy as np
import rc_lib as L
import networks as NT

OUT = "results_fairness.md"


# ------------------------------------------------------------------ C1 + C2
def arms_with_placebo(sig, inb, seeds, K):
    """Four arms + placebo, network-level, one data realisation."""
    NN = len(sig)
    mse = {a: {i: [] for i in range(NN)} for a in list(L.ARMS) + ["PLACEBO"]}
    for sd in seeds:
        own = {}
        for i in range(NN):
            W = L.make_res(1000 + i + 7 * sd)
            r = np.random.default_rng(2000 + i + 7 * sd)
            B = r.uniform(-1, 1, (L.N, 2))
            bias = r.uniform(-0.5, 0.5, L.N)
            own[i] = L.run_res(W, B, bias, sig[i])
        P = np.random.default_rng(9000 + sd).uniform(-1, 1, (L.N, K)) / np.sqrt(K)
        for i in range(NN):
            tgt = sig[i][1 + L.WASH:]
            m = len(tgt)
            So = own[i][:m]
            mse["PLAIN"][i].append(L.ridge_mse(So, tgt))
            nb = inb[i]
            if not nb:
                for a in ("CRC", "CRCQ", "PAR", "PLACEBO"):
                    mse[a][i].append(mse["PLAIN"][i][-1])
                continue
            feats = [So] + [own[j][:m] for j in nb]
            mse["CRC"][i].append(L.ridge_mse(np.hstack(feats), tgt))
            qi = So @ P
            prod = [qi * (own[j][:m] @ P) for j in nb]
            mse["CRCQ"][i].append(L.ridge_mse(np.hstack(feats + prod), tgt))
            # placebo: same blocks; within each chronological segment
            # (fit / validation / test, boundaries as in ridge_wout) the block
            # rows are circularly shifted by a random amount in [L/4, 3L/4).
            # No rows cross the fit/evaluation boundary; within-block joint
            # distribution and feature autocorrelation are preserved, only
            # synchrony with the target and the remaining features is broken.
            rngp = np.random.default_rng(7000 + sd * 100 + i)
            n_tr = int(L.TRAIN_FRAC * m)
            n_fit = max(int(0.8 * n_tr), 1)
            segs = [(0, n_fit), (n_fit, n_tr), (n_tr, m)]
            plac = []
            for k in range(len(nb)):
                blk = prod[k]
                sh = np.empty_like(blk)
                for (a, b) in segs:
                    seg = blk[a:b]
                    Ln = b - a
                    s = int(rngp.integers(max(Ln // 4, 1), max(3 * Ln // 4, 2)))
                    sh[a:b] = np.roll(seg, shift=s, axis=0)
                plac.append(sh)
            mse["PLACEBO"][i].append(L.ridge_mse(np.hstack(feats + plac), tgt))
            rp = np.random.default_rng(3000 + i + 7 * sd)
            Wp = L.make_res(4000 + i + 7 * sd)
            dch = 2 * (1 + len(nb))
            Bp = rp.uniform(-1, 1, (L.N, dch)) * np.sqrt(2.0 / dch)
            bp = rp.uniform(-0.5, 0.5, L.N)
            inp = np.hstack([sig[i]] + [sig[j] for j in nb])
            Sp = L.run_res(Wp, Bp, bp, inp)[:m]
            mse["PAR"][i].append(L.ridge_mse(Sp, tgt))
    return mse


def run_c1():
    X, Y = NT.network_a(777)
    sig = L.standardize(X, Y)
    mse = arms_with_placebo(sig, NT.INB_A, L.SEEDS5, K=L.K)
    mean = {a: [float(np.mean(mse[a][i])) for i in range(NT.NN_A)] for a in mse}
    return mean


def run_c2():
    X, Y = NT.network_a(777)
    sig = L.standardize(X, Y)
    out = {}
    for K in (10, 20, 40, 80, 160):
        mse = L.one_step_arms(sig, NT.INB_A, seeds=L.SEEDS5, K=K)
        mean = {a: [float(np.mean(mse[a][i])) for i in range(NT.NN_A)] for a in L.ARMS}
        out[K] = mean
    return out


# ------------------------------------------------------------------ C3
def run_c3():
    X, Y = NT.network_b(777)
    sig = L.standardize(X, Y)
    NB = 8 * L.N
    res = {n: [] for n in (L.N, NB)}
    for sd in L.SEEDS5:
        inp = np.hstack(sig)
        for n in (L.N, NB):
            rs = np.random.default_rng(5000 + sd)
            Ws = L.make_res(6000 + sd, n)
            Bs = rs.uniform(-1, 1, (n, 2 * NT.NN_B)) * np.sqrt(2.0 / (2 * NT.NN_B))
            bs = rs.uniform(-0.5, 0.5, n)
            Ss = L.run_res(Ws, Bs, bs, inp)
            for i in range(NT.NN_B):
                tgt = sig[i][1 + L.WASH:]
                m = len(tgt)
                res[n].append((i, L.ridge_mse(Ss[:m], tgt)))
    mean = {}
    for n in res:
        vals = {i: [] for i in range(NT.NN_B)}
        for i, v in res[n]:
            vals[i].append(v)
        mean[n] = [float(np.mean(vals[i])) for i in range(NT.NN_B)]
    return mean


# ------------------------------------------------------------------ report
def main():
    LINES = []; A = LINES.append
    A("# Fairness controls (data seed 777, five reservoir seeds)\n")

    A("## C1. Placebo arm: CRC plus a segment-shifted product block\n")
    A("Same column count q = K x d_nbr and same block distribution as CRCQ.")
    A("The fit/validation/test segments are split first; inside each segment")
    A("every neighbour block is circularly shifted by a random amount between")
    A("one quarter and three quarters of the segment length, all K columns of")
    A("a block sharing the shift. No rows cross the fit/evaluation boundary;")
    A("the shift preserves the within-block joint distribution and the feature")
    A("autocorrelation while destroying synchrony with the target. If the")
    A("CRCQ margin over CRC were a parameter-count effect, this control would")
    A("reproduce it.\n")
    m1 = run_c1()
    rows = []
    for i in range(NT.NN_A):
        rows.append([NT.LABEL_A[i], NT.CLASS_A[i]] +
                    ["%.3f" % m1[a][i] for a in ("PLAIN", "CRC", "CRCQ", "PLACEBO", "PAR")])
    A(L.md_table(["node", "class", "PLAIN", "CRC", "CRCQ", "PLACEBO", "PAR"], rows))
    intn = [i for i in range(NT.NN_A) if NT.CLASS_A[i] == "interacting"]
    sep = [i for i in range(NT.NN_A) if NT.CLASS_A[i] == "separable"]
    A("")
    A("- interacting nodes %s: CRCQ - CRC = %s; PLACEBO - CRC = %s" %
      ([i + 1 for i in intn],
       ", ".join("%+.1f%%" % L.rel(m1["CRC"][i], m1["CRCQ"][i]) for i in intn),
       ", ".join("%+.1f%%" % L.rel(m1["CRC"][i], m1["PLACEBO"][i]) for i in intn)))
    A("- separable nodes %s: CRCQ - CRC = %s; PLACEBO - CRC = %s" %
      ([i + 1 for i in sep],
       ", ".join("%+.1f%%" % L.rel(m1["CRC"][i], m1["CRCQ"][i]) for i in sep),
       ", ".join("%+.1f%%" % L.rel(m1["CRC"][i], m1["PLACEBO"][i]) for i in sep)))
    A("")

    A("## C2. Sensitivity to K (network A)\n")
    m2 = run_c2()
    rows = []
    for K in (10, 20, 40, 80, 160):
        mm = m2[K]
        gi = np.mean([L.rel(mm["CRC"][i], mm["CRCQ"][i]) for i in intn])
        gs = np.mean([L.rel(mm["CRC"][i], mm["CRCQ"][i]) for i in sep])
        rows.append([K, "%.3f" % np.mean(mm["CRC"]),
                     "%.3f" % np.mean(mm["CRCQ"]),
                     "%+.1f%%" % gi, "%+.1f%%" % gs,
                     "%.0f" % (K * np.mean([len(NT.INB_A[i]) for i in range(NT.NN_A) if NT.INB_A[i]]))])
    A(L.md_table(["K", "mean CRC", "mean CRCQ", "CRCQ-CRC interacting",
                  "CRCQ-CRC separable", "extra columns (avg node)"], rows))
    A("")

    A("## C3. Budget-matched SHARED (network B)\n")
    A("One pool fed with all sixteen channels: n = 200 (as in Table 4) against")
    A("n = 1600 = 8 x 200, the total budget of the per-dimension arms.\n")
    m3 = run_c3()
    rows = []
    for i in range(NT.NN_B):
        rows.append([NT.LABEL_B[i], "%.3f" % m3[L.N][i], "%.3f" % m3[8 * L.N][i]])
    rows.append(["**mean**", "%.3f" % np.mean(m3[L.N]), "%.3f" % np.mean(m3[8 * L.N])])
    A(L.md_table(["dim", "SHARED n=200", "SHARED n=1600"], rows))
    A("")

    txt = "\n".join(LINES)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
