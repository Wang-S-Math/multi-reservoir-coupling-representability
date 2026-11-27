# -*- coding: utf-8 -*-
"""
exp_a.py -- network A: four wirings on a six-node mixed network.

Table 3 of the manuscript. Ground-truth parent sets (networks.INB_A), five
reservoir seeds, three data seeds.

Usage: python exp_a.py [--seeds 777,101,202]
"""
import sys
import numpy as np
import rc_lib as L
import networks as NT

OUT = "results_network_a.md"


def run(data_seeds):
    rep = {s: None for s in data_seeds}
    for ds in data_seeds:
        X, Y = NT.network_a(ds)
        sig = L.standardize(X, Y)
        mse = L.one_step_arms(sig, NT.INB_A, seeds=L.SEEDS5)
        mean, std = L.summarize(mse)
        rep[ds] = dict(mean=mean, std=std, raw=mse)
        print("data seed", ds, "done", flush=True)
    return rep


def report(rep, main_seed=777):
    m = rep[main_seed]["mean"]
    s = rep[main_seed]["std"]
    LINES = []
    A = LINES.append
    A("# Network A -- four wirings, one-step NMSE (ground-truth parents)\n")
    A("6 nodes x 2 channels, sine-map family `x' = 1.8 sin(pi x) + 0.15 y + G + eps`,")
    A("`T = 3000`, burn-in 500, noise 0.005, reservoir `n = 200`, `rho = 0.5`,")
    A("sparsity 10%, projection `K = 40`.")
    A("Readout fitted on the first 70% of the record only; the ridge penalty is")
    A("chosen per arm on a 20% validation block carved out of that segment; the")
    A("last 30% is scored and never enters the fit or the normalisation.")
    A("Parents are the true in-edges of the generative model; no detection step.\n")
    A("## Table A.1 -- per-node NMSE, data seed %d (mean of 5 reservoir seeds)\n" % main_seed)
    rows = []
    for i in range(NT.NN_A):
        r = [NT.LABEL_A[i], NT.CLASS_A[i]]
        r += ["%.3f" % m[a][i] for a in L.ARMS]
        r.append("%.3f" % min(m[a][i] for a in L.ARMS))
        rows.append(r)
    A(L.md_table(["node", "class"] + list(L.ARMS) + ["best"], rows))
    A("")
    A("## Per-seed standard deviation (5 reservoir seeds)\n")
    rows = []
    for i in range(NT.NN_A):
        rows.append([NT.LABEL_A[i]] + ["%.3f" % s[a][i] for a in L.ARMS])
    A(L.md_table(["node"] + list(L.ARMS), rows))
    A("")
    A("## Derived statistics used in the text\n")
    # separable nodes: CRC vs CRCQ
    sep = [i for i in range(NT.NN_A) if NT.CLASS_A[i] == "separable"]
    intn = [i for i in range(NT.NN_A) if NT.CLASS_A[i] == "interacting"]
    A("- separable nodes %s: CRCQ - CRC = %s" %
      ([i + 1 for i in sep], ", ".join("%+.1f%%" % L.rel(m["CRC"][i], m["CRCQ"][i]) for i in sep)))
    A("- interacting nodes %s: CRCQ gain over CRC = %s" %
      ([i + 1 for i in intn], ", ".join("%.1f%%" % (-L.rel(m["CRC"][i], m["CRCQ"][i])) for i in intn)))
    A("- PAR vs CRC: %s" %
      ", ".join("node %d %+.1f%%" % (i + 1, L.rel(m["CRC"][i], m["PAR"][i])) for i in range(NT.NN_A)))
    A("- PLAIN vs CRC on coupled nodes: %s" %
      ", ".join("node %d %+.1f%%" % (i + 1, L.rel(m["CRC"][i], m["PLAIN"][i]))
                for i in range(NT.NN_A) if NT.INB_A[i]))
    A("")
    A("## Cross-seed stability\n")
    for ds in rep:
        mm = rep[ds]["mean"]
        A("- data seed %d: means PLAIN %.3f / CRC %.3f / CRCQ %.3f / PAR %.3f; "
          "separability gap (CRCQ-CRC) %s; interaction gain %s" %
          (ds, np.mean(mm["PLAIN"]), np.mean(mm["CRC"]), np.mean(mm["CRCQ"]), np.mean(mm["PAR"]),
           "/".join("%+.1f%%" % L.rel(mm["CRC"][i], mm["CRCQ"][i]) for i in sep),
           "/".join("%.1f%%" % (-L.rel(mm["CRC"][i], mm["CRCQ"][i])) for i in intn)))
    return "\n".join(LINES)


if __name__ == "__main__":
    seeds = L.DATA_SEEDS
    if len(sys.argv) > 2 and sys.argv[1] == "--seeds":
        seeds = [int(v) for v in sys.argv[2].split(",")]
    rep = run(seeds)
    txt = report(rep, main_seed=(777 if 777 in seeds else seeds[0]))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    L.dump("results_network_a.json", {str(k): {"mean": v["mean"], "std": v["std"]} for k, v in rep.items()})
    print(txt)
