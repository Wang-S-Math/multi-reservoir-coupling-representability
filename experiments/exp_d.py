# -*- coding: utf-8 -*-
"""
exp_d.py -- network D: a continuous-time ring of six coupled Rossler oscillators.

The benchmark transplants the four coupling types of Network A into a standard
continuous-time system.  Each node obeys

    dx_i/dt = -y_i - z_i + Gamma_i,   dy_i/dt = x_i + 0.2 y_i,
    dz_i/dt = 0.2 + z_i (x_i - c_i),

with Gamma_i the inter-node coupling; the target is the flow map over one
sampling interval, i.e. the state at t+1 given the state at t, which is the
continuous-time counterpart of Eq. (1) and the object classified in Section 2.
The sampling interval is DT = 1.0 with RK4 at 0.01, about one sixth of the
orbital period, so the flow map is far from the identity and keeps a
substantial dependence on the neighbour states.

Coupling types, mirroring Network A:

    Gamma_1 = 2.0 (x_2 - x_1)            diffusive, separable
    Gamma_2 = 2.5 tanh(2 x_2 x_5)        target-involving product
    Gamma_3 = 2.5 tanh(2 x_3 x_5)        target-involving product
    Gamma_4 = 1.5 tanh(0.6 x_3)          separable
    Gamma_5 = Gamma_6 = 0                isolated, uncoupled driver

Usage: python exp_d.py [--seeds 777,101,202]
"""
import sys
import numpy as np
import rc_lib as L

OUT = "results_network_d.md"

NN_D = 6
RA = 0.2
CC = np.array([5.7, 6.4, 5.2, 6.0, 5.7, 5.7])
GD, GP, GS = 2.00, 2.50, 1.50
DT_INT = 0.01
SAMP = 100                 # recorded sampling interval DT = SAMP * DT_INT
BD = 1000                  # transient samples discarded

INB_D = {0: [1], 1: [5], 2: [5], 3: [2], 4: [], 5: []}
CLASS_D = {0: "separable", 1: "interacting", 2: "interacting",
           3: "separable", 4: "none", 5: "none"}
LABEL_D = {0: "1 diffusion", 1: "2 product", 2: "3 product",
           3: "4 separable", 4: "5 isolated", 5: "6 driver"}


def rhs(s):
    x, y, z = s[:, 0], s[:, 1], s[:, 2]
    c = np.zeros(NN_D)
    c[0] += GD * (x[1] - x[0])
    c[1] += GP * np.tanh(2.0 * x[1] * x[5])
    c[2] += GP * np.tanh(2.0 * x[2] * x[5])
    c[3] += GS * np.tanh(0.6 * x[2])
    d = np.empty_like(s)
    d[:, 0] = -y - z + c
    d[:, 1] = x + RA * y
    d[:, 2] = 0.2 + z * (x - CC)
    return d


def rk4(s, dt):
    k1 = rhs(s)
    k2 = rhs(s + 0.5 * dt * k1)
    k3 = rhs(s + 0.5 * dt * k2)
    k4 = rhs(s + dt * k3)
    return s + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)


def ring(seed, T=L.T, BURN=BD):
    rng = np.random.default_rng(seed)
    s = rng.uniform(-2, 2, (NN_D, 3))
    n = T + BURN
    out = np.zeros((n, NN_D, 3))
    for k in range(n * SAMP):
        s = rk4(s, DT_INT)
        if not np.all(np.isfinite(s)) or np.max(np.abs(s)) > 1e3:
            raise RuntimeError("blow-up at step %d (seed %d)" % (k, seed))
        if k % SAMP == SAMP - 1:
            out[k // SAMP] = s
    return out[BURN:]


def standardize3(tr, frac=L.TRAIN_FRAC):
    """Per-coordinate z-scoring with training-segment moments."""
    ref = tr[:int(frac * len(tr))].reshape(-1, 3)
    mu, sd = ref.mean(0), ref.std(0)
    return [((tr[:, i] - mu) / sd) for i in range(NN_D)]


def arms(sig, seeds=L.SEEDS5, n=L.N, K=L.K):
    """One-step flow-map NMSE of the four wirings, one entry per reservoir seed."""
    T = len(sig[0])
    tgt = [s[1:] for s in sig]
    out = {a: {i: [] for i in range(NN_D)} for a in L.ARMS}
    for sd in seeds:
        own = {}
        for i in range(NN_D):
            W = L.make_res(1000 + i + 7 * sd, n)
            r = np.random.default_rng(2000 + i + 7 * sd)
            B = r.uniform(-1, 1, (n, sig[i].shape[1]))
            bias = r.uniform(-0.5, 0.5, n)
            own[i] = L.run_res(W, B, bias, sig[i], T=T)
        P = np.random.default_rng(9000 + sd).uniform(-1, 1, (n, K)) / np.sqrt(K)
        for i in range(NN_D):
            y = tgt[i][L.WASH:]
            m = len(y)
            So = own[i][:m]
            blocks = {"PLAIN": [So]}
            nb = INB_D[i]
            if nb:
                feats = [So] + [own[j][:m] for j in nb]
                blocks["CRC"] = feats
                qi = So @ P
                blocks["CRCQ"] = feats + [qi * (own[j][:m] @ P) for j in nb]
                rp = np.random.default_rng(3000 + i + 7 * sd)
                Wp = L.make_res(4000 + i + 7 * sd, n)
                dch = sig[i].shape[1] * (1 + len(nb))
                Bp = rp.uniform(-1, 1, (n, dch)) * np.sqrt(2.0 / dch)
                bp = rp.uniform(-0.5, 0.5, n)
                inp = np.hstack([sig[i]] + [sig[j] for j in nb])
                blocks["PAR"] = [L.run_res(Wp, Bp, bp, inp, T=T)[:m]]
            else:
                blocks["CRC"] = blocks["CRCQ"] = blocks["PAR"] = blocks["PLAIN"]
            for a in L.ARMS:
                out[a][i].append(L.ridge_mse(np.hstack(blocks[a]), y))
    return out


def paired(rep, a, b, i, nboot=20000, seed=0):
    """Mean relative change b vs a on node i, with a percentile bootstrap interval."""
    va = np.array(rep[a][i], float)
    vb = np.array(rep[b][i], float)
    d = 100.0 * (vb / va - 1.0)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(d), (nboot, len(d)))
    bs = d[idx].mean(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main(seeds):
    rep = {}
    for ds in seeds:
        rep[ds] = arms(standardize3(ring(ds)))
        print("data seed", ds, "done", flush=True)
    main_seed = 777 if 777 in seeds else seeds[0]
    m, s = L.summarize(rep[main_seed])
    A = []
    w = A.append
    w("# Network D -- six coupled Rossler oscillators, one-step flow-map NMSE\n")
    w("RK4 at 0.01, recorded every %d steps (DT=%.1f), T=%d, burn-in %d."
      % (SAMP, SAMP * DT_INT, L.T, BD))
    w("Coupling: 2.0(x2-x1) on node 1, 2.5 tanh(2 x_i x_6) on nodes 2-3,")
    w("1.5 tanh(0.6 x_3) on node 4; nodes 5 and 6 uncoupled.")
    w("Target = node state one sampling interval ahead (flow map of Eq. (1)).\n")
    w("## Table D.1 -- per-node NMSE, data seed %d (mean of 5 reservoir seeds)\n" % main_seed)
    rows = [[LABEL_D[i], CLASS_D[i]] + ["%.4f" % m[a][i] for a in L.ARMS]
            for i in range(NN_D)]
    w(L.md_table(["node", "class"] + list(L.ARMS), rows))
    w("")
    w("## Per-seed std (data seed %d)\n" % main_seed)
    rows = [[LABEL_D[i]] + ["%.4f" % s[a][i] for a in L.ARMS] for i in range(NN_D)]
    w(L.md_table(["node"] + list(L.ARMS), rows))
    w("")
    w("## Paired contrasts (data seed %d, 5 realisations, 20k bootstrap)\n" % main_seed)
    rows = []
    for i in range(NN_D):
        for a, b in (("CRC", "CRCQ"), ("PLAIN", "CRC"), ("CRC", "PAR")):
            d, lo, hi = paired(rep[main_seed], a, b, i)
            rows.append([LABEL_D[i], "%s->%s" % (a, b), "%.1f%%" % d,
                         "[%.1f, %.1f]" % (lo, hi)])
    w(L.md_table(["node", "contrast", "change", "95% interval"], rows))
    w("")
    w("## Across data seeds\n")
    rows = []
    for ds in seeds:
        mm, _ = L.summarize(rep[ds])
        rows.append([str(ds)] + ["%.4f" % mm[a][1] for a in L.ARMS])
    w(L.md_table(["seed", "n2 PLAIN", "n2 CRC", "n2 CRCQ", "n2 PAR"], rows))
    w("")
    return "\n".join(A)


if __name__ == "__main__":
    data_seeds = L.DATA_SEEDS
    if len(sys.argv) > 2 and sys.argv[1] == "--seeds":
        data_seeds = [int(v) for v in sys.argv[2].split(",")]
    txt = main(data_seeds)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    print(txt)
