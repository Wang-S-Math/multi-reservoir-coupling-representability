# -*- coding: utf-8 -*-
"""
exp_aprime.py -- network A': the closed-loop port (free-running horizon).

Table 6 of the manuscript. The topology and couplings of network A are ported
onto the quasi-periodic family, where the physical ceiling is thousands of
steps. Four wirings, three reservoir seeds, 150 evaluation windows, no
evaluation cap. METHOD A: per-node NMSE curves are first averaged over all
windows and seeds; every entry is the first passage of that AVERAGED curve
through THR = 0.1 (horizon of the averaged curve, not an average of
per-rollout horizons).

Usage: python exp_aprime.py [HCAP=6000]
"""
import sys
import numpy as np
import rc_lib as L
import networks as NT

HCAP = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
THR = 0.1
HWIN = 300
OUT = "results_network_aprime.md"
CSV = "curves_network_aprime.csv"


def heff(curve, thr, stop):
    for h in range(1, stop + 1):
        if curve[h] >= thr:
            return h - 1, False
    return stop, True


def main():
    NN = NT.NN_P
    TREC = L.T + HCAP + 64
    X, Y = NT.network_aprime(777, T=TREC, BURN=L.BURN)
    sig = [np.column_stack([X[i], Y[i]]) for i in range(NN)]
    sig = [(Z - Z[:L.T].mean(0)) / Z[:L.T].std(0) for Z in sig]
    mu = X[:, :L.T].mean(1); sd = X[:, :L.T].std(1)
    XN = (X - mu[:, None]) / sd[:, None]

    inb = NT.INB_P
    starts = np.arange(int(0.7 * L.T), L.T - HWIN - 1, 4)
    n_win = len(starts)
    print("windows:", n_win, " HCAP:", HCAP, flush=True)

    def make_state(sd_seed):
        own, own_tf, par_r, par_tf = {}, {}, {}, {}
        for i in range(NN):
            W = L.make_res(1000 + i + 7 * sd_seed)
            r = np.random.default_rng(2000 + i + 7 * sd_seed)
            B = r.uniform(-1, 1, (L.N, 2))
            bias = r.uniform(-0.5, 0.5, L.N)
            own[i] = (W, B, bias)
            own_tf[i] = L.run_res(W, B, bias, sig[i][:L.T], T=L.T, WASH=L.WASH)
            if inb[i]:                      # PAR draws its own pool
                rp = np.random.default_rng(3000 + i + 7 * sd_seed)
                Wp = L.make_res(4000 + i + 7 * sd_seed)
                dch = 2 * (1 + len(inb[i]))
                Bp = rp.uniform(-1, 1, (L.N, dch)) * np.sqrt(2.0 / dch)
                bp = rp.uniform(-0.5, 0.5, L.N)
                inp = np.hstack([sig[i][:L.T]] + [sig[j][:L.T] for j in inb[i]])
                par_r[i] = (Wp, Bp, bp)
                par_tf[i] = L.run_res(Wp, Bp, bp, inp, T=L.T, WASH=L.WASH)
            else:                           # nothing to fuse: same pool as PLAIN
                par_r[i] = own[i]
                par_tf[i] = own_tf[i]
        P = np.random.default_rng(9000 + sd_seed).uniform(-1, 1, (L.N, L.K)) / np.sqrt(L.K)

        m = L.T - 1 - L.WASH
        def feats(a, i):
            if a == "PLAIN":
                return [own_tf[i][:m]]
            if a == "CRC":
                return [own_tf[i][:m]] + [own_tf[j][:m] for j in inb[i]]
            if a == "CRCQ":
                f = [own_tf[i][:m]] + [own_tf[j][:m] for j in inb[i]]
                qi = own_tf[i][:m] @ P
                return f + [qi * (own_tf[j][:m] @ P) for j in inb[i]]
            return [par_tf[i][:m]]
        tgt = {i: sig[i][1 + L.WASH:L.T][:m] for i in range(NN)}
        ro = {a: {i: L.ridge_wout(np.hstack(feats(a, i)), tgt[i]) for i in range(NN)}
              for a in L.ARMS}

        fns = {}
        for a in L.ARMS:
            if a == "PAR":
                S = {i: par_tf[i][starts - L.WASH] for i in range(NN)}
            else:
                S = {i: own_tf[i][starts - L.WASH] for i in range(NN)}

            def step(h, a=a, S=S, ro=ro, P=P):
                pred = np.zeros((n_win, NN, 2))
                for i in range(NN):
                    if a == "PLAIN" or a == "PAR":
                        f = [S[i]]
                    elif a == "CRC":
                        f = [S[i]] + [S[j] for j in inb[i]]
                    else:
                        f = [S[i]] + [S[j] for j in inb[i]]
                        qi = S[i] @ P
                        f += [qi * (S[j] @ P) for j in inb[i]]
                    Wout, mu_r, ym_r = ro[a][i]
                    pred[:, i] = (np.hstack(f) - mu_r) @ Wout + ym_r
                for i in range(NN):
                    if a == "PAR":
                        U = np.hstack([pred[:, i]] + [pred[:, j] for j in inb[i]])
                        W, B, bias = par_r[i]
                    else:
                        U = pred[:, i]
                        W, B, bias = own[i]
                    S[i] = np.tanh(S[i] @ W.T + U @ B.T + bias)
                err = np.array([np.sum((pred[:, i] - sig[i][starts + h + 1]) ** 2)
                                for i in range(NN)])
                return err / n_win
            fns[a] = step
        return fns

    states = {s: make_state(s) for s in L.SEEDS3}
    nmse = {a: np.zeros((HCAP + 1, NN)) for a in L.ARMS}
    stoph = {}
    for a in L.ARMS:
        for h in range(HCAP):
            acc = np.zeros(NN)
            for s in L.SEEDS3:
                acc += states[s][a](h)
            nmse[a][h + 1] = acc / len(L.SEEDS3)
            if np.all(nmse[a][h + 1] >= 1.0):
                break
        stoph[a] = h + 1
        print("  arm", a, "stop", stoph[a], flush=True)

    H = {}; C = {}
    for a in L.ARMS:
        H[a] = []; C[a] = []
        for i in range(NN):
            hh, cc = heff(nmse[a][:, i], THR, stoph[a])
            H[a].append(hh); C[a].append(cc)

    rows = []
    for i in range(NN):
        rows.append([NT.LABEL_P[i], NT.CLASS_P[i]] +
                    ["%d%s" % (H[a][i], "+" if C[a][i] else "") for a in L.ARMS])
    rows.append(["**mean**", ""] + ["**%.1f**" % np.mean(H[a]) for a in L.ARMS])
    txt = ["# Network A' -- free-running horizon H_eff at NMSE 0.1, uncapped\n",
           "Quasi-periodic rotation with radial return; topology and couplings of",
           "network A. 150 evaluation windows x 3 reservoir seeds; the per-node NMSE",
           "curves are averaged over windows and seeds FIRST, and each entry is",
           "the first passage of the averaged curve (`+` marks a value still",
           "censored at HCAP = %d).\n" % HCAP,
           L.md_table(["node", "class"] + list(L.ARMS), rows), ""]

    # secondary facts used in the text
    txt.append("## Ratios\n")
    for i in range(NN):
        txt.append("- node %d (%s): CRC %d, CRCQ %d, factor %.1f" %
                   (i + 1, NT.CLASS_P[i], H["CRC"][i], H["CRCQ"][i],
                    H["CRCQ"][i] / max(H["CRC"][i], 1)))
    txt.append("- network mean: PLAIN %.1f / CRC %.1f / CRCQ %.1f / PAR %.1f" %
               tuple(np.mean(H[a]) for a in L.ARMS))
    txt = "\n".join(txt)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    np.savetxt(CSV, np.column_stack([np.arange(HCAP + 1)] +
                                    [nmse[a] for a in L.ARMS]),
               delimiter=",", header="h," + ",".join("%s_n%d" % (a, i + 1)
                                                    for a in L.ARMS for i in range(NN)),
               comments="")
    L.dump("results_network_aprime.json",
           {"H": H, "censored": C, "stop": stoph})
    print(txt)


if __name__ == "__main__":
    main()
