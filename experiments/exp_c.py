# -*- coding: utf-8 -*-
"""
exp_c.py -- network C: the coupling-type library.

Table 5 of the manuscript. Eleven nodes, one functional form each, all with
instantaneous couplings of the form of Eq. (1); every node is in class.

Usage: python exp_c.py [--seeds 777,101,202]
"""
import sys
import numpy as np
import rc_lib as L
import networks as NT

OUT = "results_network_c.md"


def run(data_seeds):
    rep = {}
    for ds in data_seeds:
        X, Y = NT.network_c(ds)
        sig = L.standardize(X, Y)
        mse = L.one_step_arms(sig, NT.INB_C, seeds=L.SEEDS5)
        mean, std = L.summarize(mse)
        rep[ds] = dict(mean=mean, std=std)
        print("data seed", ds, "done", flush=True)
    return rep


def report(rep, main_seed=777):
    m = rep[main_seed]["mean"]; s = rep[main_seed]["std"]
    LINES = []; A = LINES.append
    A("# Network C -- coupling-type library, eleven in-class nodes\n")
    A("Eleven nodes, one coupling functional per node, all instantaneous")
    A("couplings of the form of Eq. (1). `T = 3000`, `n = 200` per pool, five")
    A("reservoir seeds, ground-truth parents.\n")
    A("## Table C.1 -- per-node NMSE, data seed %d\n" % main_seed)
    rows = []
    for i in NT.IN_CLASS_C:
        r = ["%d" % (i + 1), NT.FORM_C[i], NT.CLASS_C[i]]
        r += ["%.3f" % m[a][i] for a in L.ARMS]
        r.append("%.3f" % min(m[a][i] for a in L.ARMS))
        rows.append(r)
    A(L.md_table(["node", "coupling form", "class"] + list(L.ARMS) + ["best"], rows))
    A("")
    A("## Per-seed standard deviation\n")
    rows = [["%d" % (i + 1)] + ["%.3f" % s[a][i] for a in L.ARMS] for i in NT.IN_CLASS_C]
    A(L.md_table(["node"] + list(L.ARMS), rows))
    A("")
    A("## Bands\n")
    sep = [i for i in NT.IN_CLASS_C if NT.CLASS_C[i] == "separable"]
    inter = [i for i in NT.IN_CLASS_C if NT.CLASS_C[i] == "interacting"]
    nbr = [i for i in NT.IN_CLASS_C if NT.CLASS_C[i] == "neighbour pair"]
    A("- separable %s: CRCQ - CRC = %s; CRCQ vs PLAIN = %s" %
      ([i + 1 for i in sep],
       ", ".join("%+.1f%%" % L.rel(m["CRC"][i], m["CRCQ"][i]) for i in sep),
       ", ".join("%+.1f%%" % L.rel(m["CRCQ"][i], m["PLAIN"][i]) for i in sep)))
    A("- self x neighbour (interacting) %s: CRCQ gain over CRC = %s" %
      ([i + 1 for i in inter],
       ", ".join("%.1f%%" % (-L.rel(m["CRC"][i], m["CRCQ"][i])) for i in inter)))
    A("- neighbour pair %s: CRCQ gain over CRC = %s" %
      ([i + 1 for i in nbr],
       ", ".join("%.1f%%" % (-L.rel(m["CRC"][i], m["CRCQ"][i])) for i in nbr)))
    joint = [i for i in NT.IN_CLASS_C if NT.CLASS_C[i] == "joint"][0]
    A("- joint (node %d): spread over the four wirings = %.3f (min %.3f, max %.3f)" %
      (joint + 1,
       max(m[a][joint] for a in L.ARMS) - min(m[a][joint] for a in L.ARMS),
       min(m[a][joint] for a in L.ARMS), max(m[a][joint] for a in L.ARMS)))
    A("- PAR range on coupled nodes: %.3f -- %.3f" %
      (min(m["PAR"][i] for i in NT.IN_CLASS_C if NT.INB_C[i]),
       max(m["PAR"][i] for i in NT.IN_CLASS_C if NT.INB_C[i])))
    A("- PAR best on: %s" %
      ([i + 1 for i in NT.IN_CLASS_C if m["PAR"][i] <= min(m[a][i] for a in L.ARMS) + 1e-9] or "none"))
    A("")
    A("## Cross-seed stability\n")
    for ds in rep:
        mm = rep[ds]["mean"]
        A("- data seed %d: means PLAIN %.3f / CRC %.3f / CRCQ %.3f / PAR %.3f" %
          (ds, np.mean([mm["PLAIN"][i] for i in NT.IN_CLASS_C]),
           np.mean([mm["CRC"][i] for i in NT.IN_CLASS_C]),
           np.mean([mm["CRCQ"][i] for i in NT.IN_CLASS_C]),
           np.mean([mm["PAR"][i] for i in NT.IN_CLASS_C])))
    return "\n".join(LINES)


if __name__ == "__main__":
    seeds = L.DATA_SEEDS
    if len(sys.argv) > 2 and sys.argv[1] == "--seeds":
        seeds = [int(v) for v in sys.argv[2].split(",")]
    rep = run(seeds)
    txt = report(rep, main_seed=(777 if 777 in seeds else seeds[0]))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    L.dump("results_network_c.json", {str(k): {"mean": v["mean"], "std": v["std"]} for k, v in rep.items()})
    print(txt)
