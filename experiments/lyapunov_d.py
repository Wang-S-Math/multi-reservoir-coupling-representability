# -*- coding: utf-8 -*-
"""lyapunov_d.py -- largest Lyapunov exponent of the network D ring.

The Jacobian of the 18-dimensional coupled flow is formed by central
differences and the full tangent basis is renormalised by QR at every step; the
largest exponent is the largest diagonal average.  Reporting the first diagonal
entry instead is wrong, because the QR ordering does not track the Lyapunov
ordering.

Returns +0.11 for the ring of Section 5.6.
"""
import numpy as np
import exp_d as D

NN, DD = 6, 3
NF = NN * DD


def rhs_flat(v):
    return D.rhs(v.reshape(NN, DD)).reshape(NF)


def jac(v, h=1e-6):
    J = np.zeros((NF, NF))
    for k in range(NF):
        e = np.zeros(NF)
        e[k] = h
        J[:, k] = (rhs_flat(v + e) - rhs_flat(v - e)) / (2 * h)
    return J


def spectrum(steps=60000, dt=0.005, burn=5000, seed=777):
    rng = np.random.default_rng(seed)
    v = rng.uniform(-2, 2, (NN, DD)).reshape(NF).copy()
    Q = np.eye(NF)
    acc = np.zeros(NF)
    cnt = 0
    for _ in range(steps):
        k1 = rhs_flat(v)
        k2 = rhs_flat(v + 0.5 * dt * k1)
        k3 = rhs_flat(v + 0.5 * dt * k2)
        k4 = rhs_flat(v + dt * k3)
        v = v + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        Q = Q + dt * (jac(v) @ Q)
        Q, R = np.linalg.qr(Q)
        if _ >= burn:
            acc += np.log(np.abs(np.diag(R)))
            cnt += 1
    return np.sort(acc / (cnt * dt))[::-1]


if __name__ == "__main__":
    lam = spectrum()
    print("network D: lambda_max = %+.3f  (next three: %+.3f %+.3f %+.3f)"
          % (lam[0], lam[1], lam[2], lam[3]))
