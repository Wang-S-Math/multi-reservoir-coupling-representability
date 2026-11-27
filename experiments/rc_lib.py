# -*- coding: utf-8 -*-
"""
rc_lib.py -- shared harness for the four-wiring comparison.

Design fixed by the manuscript (Section 2 and 4):

  PLAIN   own pool, own readout, no neighbour block
  CRC     own pool + neighbours' pools, linear readout
  CRCQ    CRC + (R_i P) o (R_j P) blocks, Eq. (4)          [projection width K]
  PAR     one pool fed with [s_i; s_j...], fixed total budget n

Everything here is a *measurement*: the neighbour set of every node is the
ground-truth parent set of the generating network. No edge detection, no
interaction test, no architecture selection, no fusion arm. The four wirings
are trained on the same data and compared.

Numerical conventions are those of the recorded runs that produced the
manuscript tables (reservoir seeds 1000+i+7*sd / 2000+i+7*sd for the own pool,
3000+i+7*sd / 4000+i+7*sd for the PAR pool, projection seed 9000+sd), so a
re-run of the suite reproduces the published numbers.
"""
import json
import os
import numpy as np

# ---------------------------------------------------------------- constants
T = 3000
BURN = 500
N = 200          # neurons per pool
RHO = 0.5
SPARSITY = 0.1
LAM = 1e-6
WASH = 100
K = 40           # CRCQ projection width
SEEDS5 = [11, 22, 33, 44, 55]
SEEDS3 = [11, 22, 33]
DATA_SEEDS = [777, 101, 202]
ARMS = ("PLAIN", "CRC", "CRCQ", "PAR")
TRAIN_FRAC = 0.7  # chronological split: fit on the first 70%, score on the rest
LAM_GRID = np.logspace(-8, 1, 10)
LAM_LOG = []      # relative penalties actually selected, for the run report


# ---------------------------------------------------------------- dynamics
def sine_map(NN, coupling, seed, T=T, BURN=BURN, noise=0.005):
    """x' = 1.8 sin(pi x) + 0.15 y + G(x) + eps,  y' = 0.3 x + eps."""
    rng = np.random.default_rng(seed)
    n = T + BURN
    X = np.zeros((NN, n)); Y = np.zeros((NN, n))
    x = rng.uniform(-0.5, 0.5, NN); y = rng.uniform(-0.2, 0.2, NN)
    hist = np.tile(x, (3, 1))                 # for delayed couplings
    for t in range(n):
        X[:, t] = x; Y[:, t] = y
        hist[2] = hist[1]; hist[1] = hist[0]; hist[0] = x
        c = coupling(x, hist)
        xn = 1.8 * np.sin(np.pi * x) + 0.15 * y + c + rng.normal(0, noise, NN)
        yn = 0.3 * x + rng.normal(0, noise, NN)
        x, y = xn, yn
    return X[:, BURN:], Y[:, BURN:]


def oscillator(NN, coupling, om, seed, T=T, BURN=BURN, noise=0.005):
    """Quasi-periodic rotation with radial return (network A')."""
    rng = np.random.default_rng(seed)
    n = T + BURN
    COS, SIN = np.cos(om), np.sin(om)
    X = np.zeros((NN, n)); Y = np.zeros((NN, n))
    x = rng.uniform(-1, 1, NN); y = rng.uniform(-1, 1, NN)
    for t in range(n):
        X[:, t] = x; Y[:, t] = y
        c = coupling(x)
        rad = 1.0 + 0.08 * (1.0 - (x * x + y * y))
        xn = rad * (x * COS - y * SIN) + c + rng.normal(0, noise, NN)
        yn = rad * (x * SIN + y * COS) + rng.normal(0, noise, NN)
        x, y = xn, yn
    return X[:, BURN:], Y[:, BURN:]


def standardize(X, Y, nstat=None):
    """Per-channel z-scoring.

    nstat is the length of the reference segment; by default it is the first
    70% of the record, i.e. the training segment only, so the test segment
    contributes no moment to the normalisation.
    """
    sig = []
    if nstat is None:
        nstat = int(TRAIN_FRAC * X.shape[1])
    for i in range(len(X)):
        Z = np.column_stack([X[i], Y[i]])
        ref = Z[:nstat]
        sig.append((Z - ref.mean(0)) / ref.std(0))
    return sig


# ---------------------------------------------------------------- reservoir
def make_res(seed, n=N, rho=RHO, density=SPARSITY):
    r = np.random.default_rng(seed)
    W = (r.random((n, n)) * 2 - 1) * (r.random((n, n)) < density)
    W *= rho / np.max(np.abs(np.linalg.eigvals(W)))
    return W


def run_res(W, B, bias, sig, T=T, WASH=WASH):
    x = np.zeros(W.shape[0])
    Xs = np.zeros((T - WASH, W.shape[0]))
    for t in range(T):
        x = np.tanh(W @ x + B @ sig[t] + bias)
        if t >= WASH:
            Xs[t - WASH] = x
    return Xs


def select_lam(Z, Yc, n_fit, n_tr):
    """Penalty chosen on a validation block carved out of the training tail.

    The grid is expressed relative to the mean diagonal of the feature Gram,
    i.e. to the average feature variance times the block length, so that the
    same grid is meaningful for a 200-column pool and a 700-column CRCQ block.
    """
    G = Z[:n_fit].T @ Z[:n_fit]
    b = Z[:n_fit].T @ Yc[:n_fit]
    scale = float(np.mean(np.diag(G)))
    w, V = np.linalg.eigh(G)
    Vb = V.T @ b
    best, lam_best = np.inf, LAM_GRID[0]
    for rel in LAM_GRID:
        lam = rel * scale
        W = V @ (Vb / (w + lam)[:, None])
        e = float(np.mean((Z[n_fit:n_tr] @ W - Yc[n_fit:n_tr]) ** 2))
        if e < best:
            best, lam_best = e, rel
    return float(lam_best)


def ridge_wout(X, Yt, lam=None):
    """Ridge readout fitted on the first 70% of the record only.

    Centring uses the means of that segment; with lam=None the penalty is
    chosen per arm on a 20% validation block carved out of its tail. The last
    30% contributes nothing to the fit, so the returned weights are used both
    for one-step scoring and for closed-loop rollouts without leakage.
    """
    L, d = len(Yt), X.shape[1]
    n_tr = max(int(TRAIN_FRAC * L), 2)
    n_fit = max(int(0.8 * n_tr), 1)
    mu = X[:n_tr].mean(0)
    ym = Yt[:n_tr].mean(0)
    Z = X - mu
    Yc = Yt - ym
    if lam is None:
        rel = select_lam(Z, Yc, n_fit, n_tr)
        LAM_LOG.append(rel)
        lam = rel * float(np.mean(np.diag(Z[:n_tr].T @ Z[:n_tr])))
    Wout = np.linalg.solve(Z[:n_tr].T @ Z[:n_tr] + lam * np.eye(d),
                           Z[:n_tr].T @ Yc[:n_tr])
    return Wout, mu, ym


def ridge_mse(X, Yt, lam=None):
    """Chronological 70/30 split; NMSE = unexplained variance on the last 30%."""
    n_tr = int(TRAIN_FRAC * len(Yt))
    Wout, mu, ym = ridge_wout(X, Yt, lam)
    pred = (X - mu) @ Wout + ym
    err = pred[n_tr:] - Yt[n_tr:]
    return float(np.mean(err ** 2) / np.mean(Yt[n_tr:] ** 2))


# ---------------------------------------------------------------- four wirings
def one_step_arms(sig, inb, seeds=SEEDS5, K=K, n=N):
    """Per-node one-step NMSE of the four wirings, one list per reservoir seed.

    inb[i] is the ground-truth parent list of node i (may be empty, in which
    case the three coupled wirings degenerate to PLAIN by reuse of the pool).
    """
    NN = len(sig)
    mse = {a: {i: [] for i in range(NN)} for a in ARMS}
    for sd in seeds:
        own = {}
        for i in range(NN):
            W = make_res(1000 + i + 7 * sd, n)
            r = np.random.default_rng(2000 + i + 7 * sd)
            B = r.uniform(-1, 1, (n, sig[i].shape[1]))
            bias = r.uniform(-0.5, 0.5, n)
            own[i] = run_res(W, B, bias, sig[i])
        P = np.random.default_rng(9000 + sd).uniform(-1, 1, (n, K)) / np.sqrt(K)
        for i in range(NN):
            tgt = sig[i][1 + WASH:]
            m = len(tgt)
            So = own[i][:m]
            mse["PLAIN"][i].append(ridge_mse(So, tgt))
            nb = inb[i]
            if not nb:
                for a in ("CRC", "CRCQ", "PAR"):
                    mse[a][i].append(mse["PLAIN"][i][-1])
                continue
            feats = [So] + [own[j][:m] for j in nb]
            mse["CRC"][i].append(ridge_mse(np.hstack(feats), tgt))
            qi = So @ P
            fq = feats + [qi * (own[j][:m] @ P) for j in nb]
            mse["CRCQ"][i].append(ridge_mse(np.hstack(fq), tgt))
            rp = np.random.default_rng(3000 + i + 7 * sd)
            Wp = make_res(4000 + i + 7 * sd, n)
            dch = sig[i].shape[1] * (1 + len(nb))
            Bp = rp.uniform(-1, 1, (n, dch)) * np.sqrt(2.0 / dch)
            bp = rp.uniform(-0.5, 0.5, n)
            inp = np.hstack([sig[i]] + [sig[j] for j in nb])
            Sp = run_res(Wp, Bp, bp, inp)[:m]
            mse["PAR"][i].append(ridge_mse(Sp, tgt))
    return mse


def summarize(mse, arms=ARMS):
    NN = len(mse[arms[0]])
    mean = {a: [float(np.mean(mse[a][i])) for i in range(NN)] for a in arms}
    std = {a: [float(np.std(mse[a][i])) for i in range(NN)] for a in arms}
    return mean, std


# ---------------------------------------------------------------- reporting
def md_table(header, rows, align=None):
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def dump(name, obj):
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1)
    return path


def rel(a, b):
    """b/a - 1 in percent: how much b is worse than a."""
    return 100.0 * (b / a - 1.0)
