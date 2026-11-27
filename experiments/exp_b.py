# -*- coding: utf-8 -*-
"""
exp_b.py -- network B: eight dimensions, four wirings plus one reference.

Table 4 of the manuscript. The reference is SHARED (one pool fed with all
sixteen channels: input coupling taken to the network limit). No post-hoc
"oracle" column is reported: the minimum over the four arms is attained by
construction and says nothing about any arm.

Usage: python exp_b.py [--seeds 777,101,202]
"""
import sys
import numpy as np
import rc_lib as L
import networks as NT

OUT = "results_network_b.md"


def run(data_seeds):
    rep = {}
    for ds in data_seeds:
        X, Y = NT.network_b(ds)
        sig = L.standardize(X, Y)
        mse = L.one_step_arms(sig, NT.INB_B, seeds=L.SEEDS5)
        mean, std = L.summarize(mse)
        # SHARED reference
        shared = {i: [] for i in range(NT.NN_B)}
        for sd in L.SEEDS5:
            rs = np.random.default_rng(5000 + sd)
            Ws = L.make_res(6000 + sd)
            Bs = rs.uniform(-1, 1, (L.N, 2 * NT.NN_B)) * np.sqrt(2.0 / (2 * NT.NN_B))
            bs = rs.uniform(-0.5, 0.5, L.N)
            Ss = L.run_res(Ws, Bs, bs, np.hstack(sig))
            for i in range(NT.NN_B):
                tgt = sig[i][1 + L.WASH:]
                shared[i].append(L.ridge_mse(Ss[:len(tgt)], tgt))
        mean["SHARED"] = [float(np.mean(shared[i])) for i in range(NT.NN_B)]
        std["SHARED"] = [float(np.std(shared[i])) for i in range(NT.NN_B)]
        rep[ds] = dict(mean=mean, std=std)
        print("data seed", ds, "done", flush=True)
    return rep


def report(rep, main_seed=777):
    m = rep[main_seed]["mean"]
    s = rep[main_seed]["std"]
    LINES = []; A = LINES.append
    A("# Network B -- eight dimensions, four wirings and one reference\n")
    A("Same-family dynamics (2 channels per dimension), `T = 3000`, `n = 200` per pool,")
    A("five reservoir seeds. SHARED = one pool fed with all 16 channels.\n")
    A("## Table B.1 -- per-dimension NMSE, data seed %d\n" % main_seed)
    rows = []
    order = list(L.ARMS) + ["SHARED"]
    for i in range(NT.NN_B):
        rows.append([NT.LABEL_B[i], NT.CLASS_B[i]] + ["%.3f" % m[a][i] for a in order])
    rows.append(["**mean**", ""] + ["**%.3f**" % np.mean(m[a]) for a in order])
    A(L.md_table(["dim", "class"] + order, rows))
    A("")
    A("## Per-seed standard deviation (reservoir seeds)\n")
    rows = [[NT.LABEL_B[i]] + ["%.3f" % s[a][i] for a in order]
            for i in range(NT.NN_B)]
    A(L.md_table(["dim"] + order, rows))
    A("")
    A("## Derived statistics used in the text\n")
    ring = [0, 1, 2]
    A("- CRCQ vs CRC, ring dims %s: %s" %
      ([i + 1 for i in ring], ", ".join("%.1f%%" % (-L.rel(m["CRC"][i], m["CRCQ"][i])) for i in ring)))
    A("- CRCQ vs PAR, ring dims: %s" %
      (", ".join("%.2f vs %.2f (factor %.2f)" % (m["CRCQ"][i], m["PAR"][i], m["PAR"][i] / m["CRCQ"][i])
                 for i in ring)))
    A("- rank of CRCQ per dimension: %s" %
      (", ".join("dim %d: %s" % (i + 1, "best" if m["CRCQ"][i] <= min(m[a][i] for a in L.ARMS) + 1e-9
                                 else "%+.3f behind %s" % (m["CRCQ"][i] - min(m[a][i] for a in L.ARMS),
                                                           min(L.ARMS, key=lambda a: m[a][i])))
                 for i in range(NT.NN_B))))
    A("- separable dims ordering (error): %s" %
      (", ".join("dim %d: %.3f/%.3f/%.3f/%.3f" % (i + 1, m["PLAIN"][i], m["CRC"][i], m["CRCQ"][i], m["PAR"][i])
                 for i in [3, 4])))
    A("")
    A("## Cross-seed stability\n")
    for ds in rep:
        mm = rep[ds]["mean"]
        A("- data seed %d: means PLAIN %.3f / CRC %.3f / CRCQ %.3f / PAR %.3f / SHARED %.3f" %
          (ds, np.mean(mm["PLAIN"]), np.mean(mm["CRC"]), np.mean(mm["CRCQ"]),
           np.mean(mm["PAR"]), np.mean(mm["SHARED"])))
    return "\n".join(LINES)


if __name__ == "__main__":
    seeds = L.DATA_SEEDS
    if len(sys.argv) > 2 and sys.argv[1] == "--seeds":
        seeds = [int(v) for v in sys.argv[2].split(",")]
    rep = run(seeds)
    txt = report(rep, main_seed=(777 if 777 in seeds else seeds[0]))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    L.dump("results_network_b.json", {str(k): {"mean": v["mean"], "std": v["std"]} for k, v in rep.items()})
    print(txt)
