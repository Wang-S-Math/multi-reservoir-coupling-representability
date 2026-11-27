# -*- coding: utf-8 -*-
"""Surgery 37 figures: (1) two-scales ladder, (2) per-node NMSE comparison,
(3) closed-loop port. All numbers come from the verified result JSONs /
curves CSV -- nothing is retyped by hand.

Usage: python make_figs37.py en|zh
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "experiments")
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

if LANG == "zh":
    plt.rcParams["font.family"] = ["SimHei", "sans-serif"]
    # CJK text in SimHei; math (subscripts, log ticks, the U+2212 minus) in
    # DejaVu, since SimHei has no math glyph coverage.
    plt.rcParams["mathtext.fontset"] = "dejavusans"
else:
    plt.rcParams["font.family"] = ["DejaVu Sans", "sans-serif"]
plt.rcParams.update({"font.size": 8, "axes.linewidth": 0.8,
                     "xtick.major.width": 0.7, "ytick.major.width": 0.7,
                     "axes.unicode_minus": False})

ARMS = ["PLAIN", "CRC", "CRCQ", "PAR"]
COL = {"PLAIN": "#9aa5b1", "CRC": "#4c72b0", "CRCQ": "#c44e52", "PAR": "#55a868"}

T = ({"ladder": "fig_ladder_%s.pdf", "nmse": "fig_nmse_%s.pdf",
      "cl": "fig_closedloop_%s.pdf"} if LANG == "en" else
     {"ladder": "fig_ladder_%s.pdf", "nmse": "fig_nmse_%s.pdf",
      "cl": "fig_closedloop_%s.pdf"})


def L(en, zh):
    return en if LANG == "en" else zh


def ascii_log_ticks(ax, which, ticks):
    """Plain numerals on a log axis.

    Matplotlib's default log ticks are mathtext, and under a CJK font family
    the U+2212 in $10^{-3}$ has no glyph, so it is drawn as a dummy box.
    """
    from matplotlib.ticker import FixedLocator, FixedFormatter
    a = ax.yaxis if which == "y" else ax.xaxis
    a.set_major_locator(FixedLocator(list(ticks)))
    a.set_major_formatter(FixedFormatter(["%g" % t for t in ticks]))
    a.set_minor_formatter(FixedFormatter([""] * len(ticks)))


# ============================================================== Figure 1: ladder
def fig_ladder():
    fig, (axL, axR) = plt.subplots(1, 2, figsize=(6.9, 3.4),
                                   gridspec_kw={"width_ratios": [1.0, 1.25],
                                                "wspace": 0.05})

    # ---------------- left panel: data side, five coupling classes
    axL.set_xlim(0, 10)
    axL.set_ylim(0, 10)
    axL.axis("off")
    rows = [
        (8.6, r"$\Delta\mathcal{C}_1$", L("autonomous\n(1 node)", "自治\n（1 个节点）"), "#dfe3e8"),
        (6.9, r"$\Delta\mathcal{C}_2$", L("separable\n$g_{ij}(x_j)$", "可分\n$g_{ij}(x_j)$"), "#cdd9ea"),
        (5.2, r"$\Delta\mathcal{C}_3^{\mathrm{self}}$", L("own $\\times$ neighbour\n$x_ix_j$, $\\tanh(2x_ix_j)$",
                                             "自身×邻居\n$x_ix_j$、$\\tanh(2x_ix_j)$"), "#f3cdb0"),
        (3.5, r"$\Delta\mathcal{C}_3^{\mathrm{nbr}}$", L("neighbour pair\n$x_jx_k$, $j,k\\neq i$",
                                           "邻居对\n$x_jx_k$，$j,k\\neq i$"), "#f0b3ae"),
        (1.8, r"$\Delta\mathcal{C}_4$", L("joint: 3+ nodes\n$x_ix_jx_k$", "联合：3 个以上节点\n$x_ix_jx_k$"), "#d9c2e6"),
    ]
    axL.text(5, 9.7, L("data side: coupling terms", "数据侧：耦合项"),
             ha="center", va="center", fontsize=8.8, weight="bold")
    for y, sym, lab, c in rows:
        axL.add_patch(FancyBboxPatch((0.3, y - 0.72), 9.4, 1.44,
                                     boxstyle="round,pad=0.05,rounding_size=0.28",
                                     fc=c, ec="#5a5a5a", lw=0.7))
        axL.text(1.1, y, sym, va="center", ha="left", fontsize=9)
        axL.text(9.3, y, lab, va="center", ha="right", fontsize=6.5)

    # ---------------- right panel: architecture side, nested readout classes
    axR.set_xlim(0, 10)
    axR.set_ylim(0, 10)
    axR.axis("off")
    axR.text(5, 9.7, L("architecture side: readout classes (Prop. 1)",
                       "架构侧：读出类（命题 1）"),
             ha="center", va="center", fontsize=8.8, weight="bold")

    # four concentric nested boxes, widest first so smaller ones draw on top
    nest = [
        (0.4, 2.05, 9.2, 7.0, "#eef3f8", r"$\mathcal{D}_i$",
         L("whole in-neighbourhood", "整个入邻域")),
        (2.5, 2.05, 7.1, 5.6, "#d7e5f1", r"$\Sigma_i$",
         L("pairs $\\{i,j\\}$; $=\\mathcal{D}_i$ if one nbr",
           "节点对 $\\{i,j\\}$；单邻居时 $=\\mathcal{D}_i$")),
        (4.6, 2.05, 5.0, 4.2, "#bcd4e8", r"$\mathcal{A}_i$",
         L("additive", "可加")),
        (6.7, 2.05, 2.9, 2.8, "#9fc0dd", r"$\mathcal{U}_i$",
         L("own $x_i$", "仅 $x_i$")),
    ]
    for k, (x, y0, wd, ht, c, sym, lab) in enumerate(nest):
        axR.add_patch(FancyBboxPatch((x, y0), wd, ht,
                                     boxstyle="round,pad=0.04,rounding_size=0.22",
                                     fc=c, ec="#37627f", lw=0.9,
                                     zorder=1 + k))
        axR.text(x + 0.22, y0 + ht - 0.45, sym, va="center", ha="left",
                 fontsize=8.6, zorder=20, color="#123a52")
        axR.text(x + wd - 0.22, y0 + ht - 0.45, lab, va="center", ha="right",
                 fontsize=6.4, zorder=20, color="#123a52")

    # wirings, each labelled inside the ring band where it closes
    wir = [(8.15, "PLAIN", "#5b6670"), (5.65, "CRC", "#4c72b0"),
           (3.55, "CRCQ", "#c44e52"), (1.45, "PAR", "#3d7f4f")]
    for x, name, col in wir:
        axR.text(x, 2.62, name, ha="center", va="center", fontsize=7.4,
                 weight="bold", color=col)

    # strictness witnesses: each crosses the left edge of the enclosing ring
    # (the third step is strict only with >= 2 supplying neighbours)
    for (xb, s) in [(6.7, r"$x_j$"), (4.6, r"$x_ix_j$"), (2.5, r"$x_ix_jx_k$")]:
        axR.annotate("", xy=(xb, 2.12), xytext=(xb, 1.15),
                     arrowprops=dict(arrowstyle="->", color="#8b1a1a", lw=1.0))
        axR.text(xb, 0.80, s + ("  $\\subseteq$" if xb < 3 else "  $\\subsetneq$"),
                 ha="center", va="center",
                 fontsize=7.0, color="#8b1a1a")


    fig.savefig(os.path.join(OUT, T["ladder"] % LANG), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, T["ladder"] % LANG).replace(".pdf", ".png"),
                dpi=170, bbox_inches="tight")
    plt.close(fig)



# ============================================================== Figure 2: bars
def fig_nmse():
    A = json.load(open(os.path.join(EXP, "results_network_a.json")))["777"]["mean"]
    B = json.load(open(os.path.join(EXP, "results_network_b.json")))["777"]["mean"]
    D = json.load(open(os.path.join(EXP, "results_network_c.json")))["777"]["mean"]

    # node lists, tick labels and stratum labels (used only for bookkeeping)
    import sys as _s
    _s.path.insert(0, EXP)
    import networks as NT

    panels = []
    panels.append(("A", list(range(6)),
                   [NT.LABEL_A[i].split()[0] for i in range(6)],
                   [NT.CLASS_A[i] for i in range(6)], A))
    panels.append(("B", list(range(8)), [str(i + 1) for i in range(8)],
                   [NT.CLASS_B[i] for i in range(8)], B))
    panels.append(("C", NT.IN_CLASS_C,
                   [str(i + 1) for i in NT.IN_CLASS_C],
                   [NT.CLASS_C[i] for i in NT.IN_CLASS_C], D))

    # The stratum of each node is recorded in Tables 4--6 and in the text, so the
    # panel carries no stratum band and no stratum legend: the horizontal axis
    # only indexes the nodes.
    fig, axes = plt.subplots(1, 3, figsize=(6.9, 2.35),
                             gridspec_kw={"width_ratios": [6, 8, 11.5],
                                          "wspace": 0.18})
    for ax, (nm, idx, labels, classes, M) in zip(axes, panels):
        w = 0.2
        xs = np.arange(len(idx))
        for k, a in enumerate(ARMS):
            v = [M[a][i] for i in idx]
            ax.bar(xs + (k - 1.5) * w, v, w * 0.95, color=COL[a],
                   label=a, ec="none", zorder=3)
        ax.set_xticks(xs)
        ax.set_xticklabels(labels, fontsize=7)
        ax.set_ylim(0, 0.46)
        ax.set_xlim(-0.6, len(idx) - 0.4)
        ax.set_title(L("network %s" % nm, "网络 %s" % nm), fontsize=8.5)
        ax.grid(axis="y", lw=0.4, color="#cccccc", zorder=0)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        # no per-bar annotations: the per-node values are tabulated in Tables 4--8
    axes[0].set_ylabel(L("one-step NMSE", "一步 NMSE"), fontsize=8)
    h2, l2 = axes[0].get_legend_handles_labels()
    axes[0].legend(h2, l2, fontsize=6.6, ncol=2, loc="upper left",
                   frameon=False, handlelength=1.0, columnspacing=0.8,
                   handletextpad=0.4)
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.17)
    fig.text(0.5, 0.015, L("node index", "节点编号"), ha="center", va="bottom",
             fontsize=8)
    fig.savefig(os.path.join(OUT, T["nmse"] % LANG), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, T["nmse"] % LANG).replace(".pdf", ".png"),
                dpi=170, bbox_inches="tight")
    plt.close(fig)


# ============================================================ Figure 3: closed
def fig_closed():
    H = json.load(open(os.path.join(EXP, "results_network_aprime.json")))["H"]
    path = os.path.join(EXP, "curves_network_aprime.csv")
    raw = np.loadtxt(path, delimiter=",", skiprows=1)
    hdr = open(path).readline().strip().split(",")[1:]
    col = {name: k for k, name in enumerate(hdr)}
    h = raw[:, 0]

    fig, (axL, axR) = plt.subplots(1, 2, figsize=(6.9, 2.7),
                                   gridspec_kw={"width_ratios": [1.15, 1.0],
                                                "wspace": 0.22})
    # Explicit dash tuples in points (matplotlib scales the "--" pattern by
    # linewidth, so at lw=1.0 the gaps shrink to ~1.6 pt and the dashed CRCQ
    # traces read as thin solid lines once the figure is scaled down into the
    # manuscript).  An explicit tuple is not scaled, keeps ~3 pt gaps, and
    # legend handles share the same pattern by construction.
    for arm, dashes in [("CRC", (None, None)), ("CRCQ", (4.0, 3.0))]:
        for node, lw in [(2, 1.5), (1, 1.0)]:
            y = raw[:, col["%s_n%d" % (arm, node)]]
            axL.plot(h, y, dashes=dashes, color=COL[arm], lw=lw,
                     label="%s · n%d" % (arm, node))
    axL.axhline(0.1, color="#8b1a1a", lw=0.8, ls=":")
    axL.set_yscale("log")
    axL.set_ylim(1e-3, 3)
    axL.set_xlim(0, 2400)
    ascii_log_ticks(axL, "y", [1e-3, 1e-2, 1e-1, 1])
    axL.set_xlabel(L("prediction step $h$", "预测步 $h$"), fontsize=8)
    axL.set_ylabel(L("NMSE", "NMSE"), fontsize=8)
    axL.grid(lw=0.4, color="#dddddd", which="both")
    axL.legend(fontsize=6.4, frameon=False, ncol=2, loc="lower right")
    for sp in ("top", "right"):
        axL.spines[sp].set_visible(False)
    axL.annotate(L("$\\mathrm{NMSE}=0.1$", "$\\mathrm{NMSE}=0.1$"),
                 xy=(60, 0.115), fontsize=6.6, color="#8b1a1a")

    ys = np.arange(6)[::-1]
    w = 0.19
    for k, a in enumerate(ARMS):
        v = [H[a][i] for i in range(6)]
        axR.barh(ys + (k - 1.5) * w, v, w * 0.95, color=COL[a], label=a)
    axR.set_xscale("log")
    axR.set_xlim(1, 6000)
    ascii_log_ticks(axR, "x", [1, 10, 100, 1000])
    axR.set_yticks(ys)
    axR.set_yticklabels([str(i + 1) for i in range(6)], fontsize=7.5)
    axR.set_xlabel(L("horizon $H_{\\mathrm{eff},i}$ (steps, log)",
                     "视界 $H_{\\mathrm{eff},i}$（步，对数）"), fontsize=8)
    axR.set_ylabel(L("node", "节点"), fontsize=8)
    axR.grid(axis="x", lw=0.4, color="#dddddd")
    axR.set_axisbelow(True)
    axR.legend(fontsize=6.4, frameon=False, ncol=4, loc="upper center",
               bbox_to_anchor=(0.5, -0.30), handlelength=1.0)
    for sp in ("top", "right"):
        axR.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, T["cl"] % LANG), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, T["cl"] % LANG).replace(".pdf", ".png"),
                dpi=170, bbox_inches="tight")
    plt.close(fig)


fig_ladder()
fig_nmse()
fig_closed()
print("figures written for", LANG)
