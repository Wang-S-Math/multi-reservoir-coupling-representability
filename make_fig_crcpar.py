# -*- coding: utf-8 -*-
"""Figure: where nonlinearity acts in CRC vs PAR (vertical pipeline compare).

Layout mirrors the inline SVG diagram reviewed by the authors: two side-by-side
pipelines (CRC lifts each node separately then couples linearly at the readout;
PAR couples the inputs first inside one shared recursion), plus a bottom
takeaway bar. All labels follow the paper's verified notation (Eq. (13),
Eq. (14), (A0) item 3, section 5.2).

Usage: python make_fig_crcpar.py en|zh
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

if LANG == "zh":
    plt.rcParams["font.family"] = ["SimHei", "sans-serif"]
    plt.rcParams["mathtext.fontset"] = "dejavusans"
else:
    plt.rcParams["font.family"] = ["DejaVu Sans", "sans-serif"]
plt.rcParams.update({"axes.unicode_minus": False})

# paper-consistent palette: CRC blue, PAR green, structural red, amber price
BLUE = "#4c72b0"
GREEN = "#55a868"
RED = "#8b1a1a"
AMBER = "#9a6b00"
INK = "#2c2c2a"
GREY_BG = "#f1efe8"
BLUE_BG = "#e3ebf4"
GREEN_BG = "#e3f0e6"
RED_BG = "#f6e7e6"
GREEN_BG2 = "#e8f2e9"


def L(en, zh):
    return en if LANG == "en" else zh


def box(ax, cx, cy, w, h, fc, ec, lines, fs=6.6, tc=None, lw=0.9):
    ax.add_patch(FancyBboxPatch((cx - w / 2.0, cy - h / 2.0), w, h,
                                boxstyle="round,pad=0.0,rounding_size=1.1",
                                fc=fc, ec=ec, lw=lw, zorder=3))
    n = len(lines)
    step = h / n
    for k, s in enumerate(lines):
        ax.text(cx, cy + h / 2.0 - step * (k + 0.5), s, ha="center",
                va="center", fontsize=fs, zorder=4,
                color=tc if tc else INK)


def arrow(ax, x0, y0, x1, y1, col):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                 mutation_scale=7, color=col, lw=0.9,
                                 zorder=2, shrinkA=0, shrinkB=1.5))


def build():
    fig, ax = plt.subplots(figsize=(6.9, 4.35))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # ---- column headers
    ax.text(26, 96.5, L("CRC: lift first, couple later",
                        "CRC：先升维，后耦合（耦合是线性的）"),
            ha="center", va="center", fontsize=8.2, weight="bold", color=BLUE)
    ax.text(76, 96.5, L("PAR: couple first, lift later",
                        "PAR：先耦合，后升维（耦合进入非线性核）"),
            ha="center", va="center", fontsize=8.2, weight="bold", color=GREEN)

    # ================= CRC column (centres: 16 and 36, merge at 26)
    box(ax, 16, 88, 16, 7, BLUE_BG, BLUE, [r"$x_0$"], fs=8)
    box(ax, 36, 88, 16, 7, BLUE_BG, BLUE, [r"$x_j$"], fs=8)
    arrow(ax, 16, 84.3, 16, 79.5, BLUE)
    arrow(ax, 36, 84.3, 36, 79.5, BLUE)

    box(ax, 16, 75, 20, 9, BLUE_BG, BLUE,
        [L("reservoir $\\Phi_0$", "储池 $\\Phi_0$"),
         L("sees $x_0$ only", "只见 $x_0$")], fs=6.6)
    box(ax, 36, 75, 20, 9, BLUE_BG, BLUE,
        [L("reservoir $\\Phi_j$", "储池 $\\Phi_j$"),
         L("sees $x_j$ only", "只见 $x_j$")], fs=6.6)
    arrow(ax, 16, 70.3, 26, 62.5, BLUE)
    arrow(ax, 36, 70.3, 26, 62.5, BLUE)

    box(ax, 26, 57.5, 44, 9, BLUE_BG, BLUE,
        [L("linear readout concatenation", "读出端线性拼接"),
         r"$w_0^{\top}\Phi_0(x_0)+w_j^{\top}\Phi_j(x_j)=f(x_0)+g(x_j)$"],
        fs=6.6)
    arrow(ax, 26, 52.8, 26, 47.5, BLUE)
    ax.text(26, 44.6, L("each node is lifted in isolation; the variables never meet",
                        "升维发生在各节点内部，变量互不见面"),
            ha="center", va="center", fontsize=6.4, color=RED)
    box(ax, 26, 36.5, 44, 10, RED_BG, RED,
        [L("span = additive single-node functions", "张成 = 可加的单节点函数"),
         r"$=\mathcal{A}_i=\mathcal{C}_{\leq 2}$ " + L("for every width $n$", "，与宽度 $n$ 无关")],
        fs=6.6)
    ax.text(26, 27.0, L(r"mixed term $G_{i,\{0,j\}}$ has nowhere to be produced:",
                        r"混合项 $G_{i,\{0,j\}}$ 无处产生："),
            ha="center", va="center", fontsize=6.4, color=RED)
    ax.text(26, 21.6, L(r"$\mathrm{dist}(G,\mathcal{F}_{\mathrm{CRC}}(i))"
                        r"\geq\|(I-\Pi_i^{\mathrm{add}})G\|$   (Eq. (13))",
                        r"$\mathrm{dist}(G,\mathcal{F}_{\mathrm{CRC}}(i))"
                        r"\geq\|(I-\Pi_i^{\mathrm{add}})G\|$（式 (13)）"),
            ha="center", va="center", fontsize=6.4, color=RED)

    # ================= PAR column (centres: 66 and 86, merge at 76)
    box(ax, 66, 88, 16, 7, GREEN_BG, GREEN, [r"$x_0$"], fs=8)
    box(ax, 86, 88, 16, 7, GREEN_BG, GREEN, [r"$x_j$"], fs=8)
    arrow(ax, 66, 84.3, 73, 79.8, GREEN)
    arrow(ax, 86, 84.3, 79, 79.8, GREEN)

    box(ax, 76, 75, 30, 9, GREEN_BG, GREEN,
        [L(r"joint input $(x_0,\,x_j)$", r"联合输入 $(x_0,\,x_j)$"),
         L("into one shared recursion", "进同一递推")], fs=6.6)
    arrow(ax, 76, 70.3, 76, 65.0, GREEN)

    box(ax, 76, 59, 30, 10, GREEN_BG, GREEN,
        [L("single reservoir $\\Psi(x_0,x_j,\\ldots)$", "单储池 $\\Psi(x_0,x_j,\\ldots)$"),
         L("recursion depends on both", "递推同时依赖两个变量")],
        fs=6.6)
    arrow(ax, 76, 53.8, 76, 48.5, GREEN)
    ax.text(76, 45.6, L("mixed terms arise inside the nonlinearity",
                        "混合项在非线性递推内部产生"),
            ha="center", va="center", fontsize=6.4, color=GREEN)
    box(ax, 76, 37.5, 30, 10, GREEN_BG2, GREEN,
        [L("state coordinates carry", "状态坐标携带"),
         L("mixed functions", "混合函数结构")],
        fs=6.6)
    box(ax, 76, 26.0, 30, 8, GREEN_BG2, GREEN,
        [L("dense in $\\mathcal{D}_i$ under (A0) item 3",
           "(A0) 第 3 条下在 $\\mathcal{D}_i$ 中稠密")],
        fs=6.6)
    ax.text(76, 19.5, L("price: multi-input dilution at finite width (Sec. 5.2)",
                        "代价：有限宽度下的多输入稀释（§5.2）"),
            ha="center", va="center", fontsize=6.4, color=AMBER)

    # ---- bottom takeaway bar
    ax.add_patch(FancyBboxPatch((3, 2.0), 94, 13.2,
                                boxstyle="round,pad=0.0,rounding_size=1.2",
                                fc=GREY_BG, ec="#888780", lw=0.7, zorder=1))
    ax.text(50, 10.6, L("The decisive question is not whether lifting occurs,\n"
                        "but whether the lifted functions see several coupled variables at once.",
                        "决定性因素不是有没有升维，而是升维函数是否同时看到多个耦合变量。"),
            ha="center", va="center", fontsize=6.8, weight="bold")
    ax.text(50, 5.2, L("CRC's function-space coupling is a linear sum and cannot raise the ANOVA order;\n"
                       r"CRCQ adds the product $\Phi_0\odot\Phi_j$ at the feature layer (Eq. (14)).",
                       r"CRC 的泛函空间耦合是线性求和，不升高 ANOVA 阶；CRCQ 在特征层补入乘积 $\Phi_0\odot\Phi_j$（式 (14)）。"),
            ha="center", va="center", fontsize=6.3)

    name = "fig_crcpar_pipeline_%s.pdf" % LANG
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    fig.savefig(os.path.join(OUT, name.replace(".pdf", ".png")), dpi=200,
                bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


build()
