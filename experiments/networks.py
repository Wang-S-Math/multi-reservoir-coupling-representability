# -*- coding: utf-8 -*-
"""
networks.py -- the three one-step testbeds and the closed-loop port, with the
ground-truth parent set of every node.

The parent set is part of the generative model, not an estimate: this is what
"the class of every node is known by construction" means in Section 4.
All three sine-map testbeds use instantaneous couplings of the form of Eq. (1).
"""
import numpy as np
from rc_lib import sine_map, oscillator

# ------------------------------------------------------------------ network A
NN_A = 6


def coupling_A(x, hist):
    c = np.zeros(NN_A)
    c[0] += 0.3 * (x[1] - x[0])                 # 2 -> 1  diffusive
    c[1] += 0.3 * (x[0] - x[1])                 # 1 -> 2  diffusive
    c[1] += 1.0 * np.tanh(2.0 * x[1] * x[5])    # 6 -> 2  product (own x nbr)
    c[2] += 1.0 * np.tanh(2.0 * x[2] * x[5])    # 6 -> 3  product (own x nbr)
    c[3] += 0.7 * np.tanh(2.0 * x[2])           # 3 -> 4  separable nonlinear
    return c


INB_A = {0: [1], 1: [0, 5], 2: [5], 3: [2], 4: [], 5: []}
CLASS_A = {0: "separable", 1: "interacting", 2: "interacting",
           3: "separable", 4: "none", 5: "none"}
LABEL_A = {0: "1 diffusion", 1: "2 mixed", 2: "3 product",
           3: "4 separable", 4: "5 isolated", 5: "6 driver"}


def network_a(seed):
    return sine_map(NN_A, coupling_A, seed)

# ------------------------------------------------------------------ network B
NN_B = 8


def coupling_B(x, hist):
    c = np.zeros(NN_B)
    c[1] += 1.0 * np.tanh(2.0 * x[0] * x[1])    # 1 -> 2  product ring
    c[2] += 1.0 * np.tanh(2.0 * x[1] * x[2])    # 2 -> 3  product ring
    c[0] += 1.0 * np.tanh(2.0 * x[2] * x[0])    # 3 -> 1  product ring
    c[6] += 1.0 * np.tanh(2.0 * x[5] * x[6])    # 6 -> 7  product pair
    c[5] += 1.0 * np.tanh(2.0 * x[6] * x[5])    # 7 -> 6  product pair
    c[3] += 0.7 * np.tanh(2.0 * x[1])           # 2 -> 4  separable
    c[4] += 0.3 * (x[2] - x[4])                 # 3 -> 5  diffusive
    return c


INB_B = {0: [2], 1: [0], 2: [1], 3: [1], 4: [2], 5: [6], 6: [5], 7: []}
CLASS_B = {0: "interacting", 1: "interacting", 2: "interacting",
           3: "separable", 4: "separable", 5: "interacting",
           6: "interacting", 7: "none"}
LABEL_B = {0: "1 product ring", 1: "2 product ring", 2: "3 product ring",
           3: "4 separable", 4: "5 diffusion", 5: "6 product pair",
           6: "7 product pair", 7: "8 isolated"}


def network_b(seed):
    return sine_map(NN_B, coupling_B, seed)

# ------------------------------------------------------------------ network C
NN_C = 11
GAIN11 = 0.22


def coupling_C(x, hist):
    c = np.zeros(NN_C)
    c[0] += 0.3 * (x[1] - x[0])                       # 1   diffusive
    c[1] += 0.25 * x[0]                               # 2   linear mixing
    c[2] += 0.7 * np.tanh(2.0 * x[3])                 # 3   separable tanh
    c[3] += 0.6 * np.sin(1.5 * x[2])                  # 4   sine
    c[4] += 0.9 * np.tanh(1.5 * x[4] * x[5])          # 5   own x neighbour
    c[5] += 0.5 * np.tanh(2.0 * x[6] * x[7])          # 6   neighbour x neighbour
    c[6] += 0.35 * x[7] / (1.0 + np.abs(x[5]))        # 7   ratio
    c[7] += 0.3 * x[8] * x[8]                         # 8   power
    # former node 9 gating and node 10 delay removed; index 8 now uncoupled
    c[9] += GAIN11 * x[10] * x[9] * x[1]              # 10  three-channel cubic
    return c


# all eleven nodes are now in class; no finite-delay node remains.
INB_C = {0: [1], 1: [0], 2: [3], 3: [2], 4: [5], 5: [6, 7], 6: [7, 5],
         7: [8], 8: [], 9: [10, 1], 10: []}
IN_CLASS_C = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
CLASS_C = {0: "separable", 1: "separable", 2: "separable", 3: "separable",
           4: "interacting", 5: "neighbour pair", 6: "neighbour pair",
           7: "separable", 8: "none", 9: "joint", 10: "none"}
FORM_C = {0: r"$0.3(x_2-x_1)$", 1: r"$0.25x_1$", 2: r"$0.7\tanh(2x_4)$",
          3: r"$0.6\sin(1.5x_3)$", 4: r"$0.9\tanh(1.5x_5x_6)$",
          5: r"$0.5\tanh(2x_7x_8)$", 6: r"$0.35x_8/(1+|x_6|)$",
          7: r"$0.3x_9^2$", 8: "none",
          9: r"$0.22x_{11}x_{10}x_2$", 10: "none"}


def network_c(seed):
    return sine_map(NN_C, coupling_C, seed)

# ------------------------------------------------------------------ network A'
NN_P = 6
OM = np.array([0.61, 0.83, 1.07, 0.47, 1.31, 0.71])


def coupling_P(x):
    c = np.zeros(NN_P)
    c[0] += 0.25 * x[1]                        # 2 -> 1  neighbour part of diffusive edge (target-only term absorbed into F_i)
    c[1] += 0.25 * x[0]                        # 1 -> 2  neighbour part of diffusive edge (target-only term absorbed into F_i)
    c[1] += 0.50 * np.tanh(2.0 * x[5] * x[1])  # 6 -> 2  product
    c[2] += 0.50 * np.tanh(2.0 * x[5] * x[2])  # 6 -> 3  product
    c[3] += 0.40 * np.tanh(2.0 * x[2])         # 3 -> 4  separable
    return c


INB_P = {0: [1], 1: [0, 5], 2: [5], 3: [2], 4: [], 5: []}
CLASS_P = CLASS_A
LABEL_P = LABEL_A


def network_aprime(seed, T=3000, BURN=500):
    return oscillator(NN_P, coupling_P, OM, seed, T=T, BURN=BURN)
