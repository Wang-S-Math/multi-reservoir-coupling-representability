# -*- coding: utf-8 -*-
"""lyapunov.py -- largest Lyapunov exponent of the deterministic testbeds.

Section 5.4 quotes lambda_max = +1.22 for network C (the sine-map library), and
Section 5.3 calls networks A and B strongly chaotic.  The generative noise of
Eq. (1) would swamp any tangent estimate, so the exponent is computed on the
*noise-free* map with the Benettin algorithm: one tangent vector, renormalised at
every step, the Jacobian-vector product taken by central differences along that
vector.

All three networks use instantaneous couplings, so the tangent space has
dimension 2*NN.

Expected output (T = 40000, burn = 3000, 3 initial conditions):
    A  +1.16    B  +1.04    C  (recompute after removing the delay node)

Usage: python lyapunov.py [--T 40000] [--burn 3000] [--reps 3]
"""
import argparse
import numpy as np
import networks as NT

NETS = [("A", NT.NN_A, NT.coupling_A),
        ("B", NT.NN_B, NT.coupling_B),
        ("C", NT.NN_C, NT.coupling_C)]


def make_step(NN, coupling):
    """One step of the deterministic map [x, y], all couplings instantaneous."""
    def step(s):
        x = s[:NN]
        y = s[NN:2 * NN]
        hist = np.zeros((3, NN))
        hist[0] = x
        c = coupling(x, hist)
        xn = 1.8 * np.sin(np.pi * x) + 0.15 * y + c
        return np.concatenate([xn, 0.3 * x])
    return step


def lle(step, s0, T, burn, eps=1e-7, rng=None):
    s = s0.copy()
    for _ in range(burn):
        s = step(s)
    v = rng.normal(size=s.size)
    v /= np.linalg.norm(v)
    acc = 0.0
    for _ in range(T):
        w = (step(s + eps * v) - step(s - eps * v)) / (2.0 * eps)
        nw = np.linalg.norm(w)
        acc += np.log(nw)
        v = w / nw
        s = step(s)
    return acc / T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--T", type=int, default=40000)
    ap.add_argument("--burn", type=int, default=3000)
    ap.add_argument("--reps", type=int, default=3)
    args = ap.parse_args()

    print("largest Lyapunov exponent, noise-free map, Benettin + central differences")
    print("T = %d, burn = %d, %d initial conditions\n" % (args.T, args.burn, args.reps))
    print("| network | lambda_max | spread |")
    print("|---|---|---|")
    for name, NN, coupling in NETS:
        step = make_step(NN, coupling)
        vals = []
        for k in range(args.reps):
            rng = np.random.default_rng(100 + k)
            s0 = rng.uniform(-1, 1, 2 * NN)
            vals.append(lle(step, s0, args.T, args.burn, rng=rng))
        print("| %s | %+.2f | %.3f |" % (name, np.mean(vals), np.std(vals)))


if __name__ == "__main__":
    main()
