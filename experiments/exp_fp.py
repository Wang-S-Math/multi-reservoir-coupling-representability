# -*- coding: utf-8 -*-
"""
exp_fp.py -- controlled false-positive control on network A.

The four-wiring comparison of Section 4 uses true parent sets. This control
asks what happens when the candidate set handed to the wirings contains
parents that do not exist: the class of the node is unchanged, only the
candidate set is inflated. Two non-parents are added to four nodes.

Readout coupling (CRC, CRCQ) sees a block that carries no target information
and the ridge readout down-weights it, so the error barely moves; input fusion
(PAR) must encode two extra coordinates at a fixed budget, so it degrades to
roughly the error of a pool driven by everything.

Usage: python exp_fp.py
"""
import numpy as np
import rc_lib as L
import networks as NT

OUT = "results_false_positive.md"


def arms_with(sig, cand, seeds=L.SEEDS5):
    """Same four wirings, but with a caller-supplied candidate set."""
    return L.one_step_arms(sig, cand, seeds=seeds)


def main():
    X, Y = NT.network_a(777)
    sig = L.standardize(X, Y)
    true_mean, true_std = L.summarize(L.one_step_arms(sig, NT.INB_A, seeds=L.SEEDS5))

    cases = {
        5: [1, 2],            # driver: no parents, two pure false positives
        4: [1, 2],            # isolated: same
        0: [1, 2, 5],         # separable: true parent 2 + two false
        1: [0, 1, 2, 5],      # mixed: true parents 1 and 6 + two false
    }
    rows = []
    detail = {}
    for i, cand in cases.items():
        m, s = L.summarize(arms_with(sig, {k: (cand if k == i else NT.INB_A[k])
                                          for k in range(NT.NN_A)}))
        detail[i] = m
        rows.append([NT.LABEL_A[i], "{%s}" % ",".join(str(j + 1) for j in sorted(cand))] +
                    ["%.3f" % m[a][i] for a in L.ARMS] +
                    ["%.3f" % true_mean[a][i] for a in L.ARMS])

    LINES = []; A = LINES.append
    A("# Network A -- controlled false-positive control (data seed 777)\n")
    A("Candidate set inflated with two non-parents; the true parent set is")
    A("`%s` for node 1, `%s` for node 2, and empty for nodes 5 and 6.\n" %
      (NT.INB_A[0], NT.INB_A[1]))
    A("## Inflated candidate set vs true candidate set\n")
    hdr = ["node", "candidate", "PLAIN", "CRC", "CRCQ", "PAR",
           "PLAIN*", "CRC*", "CRCQ*", "PAR*"]
    A(L.md_table(hdr, rows))
    A("")
    A("Starred columns are the same node under its true candidate set (Table 3).\n")
    A("## Reading\n")
    for i in cases:
        m = detail[i]; t = true_mean
        A("- %s: with the inflated set CRC %+.1f%%, CRCQ %+.1f%%, PAR %+.1f%% "
          "relative to the true set (PAR: %.3f vs %.3f)" %
          (NT.LABEL_A[i], L.rel(t["CRC"][i], m["CRC"][i]),
           L.rel(t["CRCQ"][i], m["CRCQ"][i]), L.rel(t["PAR"][i], m["PAR"][i]),
           m["PAR"][i], t["PAR"][i]))
    txt = "\n".join(LINES)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    L.dump("results_false_positive.json", {str(k): v for k, v in detail.items()})
    print(txt)


if __name__ == "__main__":
    main()
