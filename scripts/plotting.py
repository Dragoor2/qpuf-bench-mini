"""Acceptance probability vs number of swap tests M, for honest provers and a forger.

Run from the repo root:  python -m scripts.plotting
Output: figures/acceptance.png
"""
import math
import os

import numpy as np
import matplotlib.pyplot as plt

from qpuf.model import QPUF, HonestProver
from qpuf.adversary import HaarForger
from qpuf.verification import enroll, verify, accept_all, accept_threshold

SEED = 1234
D = 8                            # dimension (3 qubits)
PS = [0, 0.05, 0.1, 0.2]         # honest noise levels
MS = [1, 2, 5, 10, 20, 50, 100]  # numbers of swap tests (Monte Carlo points)
TRIALS = 1000                    # Monte Carlo trials per point


def q_honest(p, D):
    """Per-test pass probability of the honest prover (depolarizing noise p)."""
    return (2 - p + p/D) / 2


def q_forger(D):
    """Per-test pass probability of the Haar-random forger."""
    return (1 + 1/D) / 2


def prob_all_pass(q, M):
    """Probability that all M independent tests pass."""
    return q ** M


def prob_at_least(q, M, tau):
    """Probability that at least a fraction tau of M independent tests pass."""
    k_min = math.ceil(tau * M)
    total = 0.0
    for k in range(k_min, M + 1):
        total += math.comb(M, k) * q ** k * (1 - q) ** (M - k)
    return total


def simulate(prover_type, p, tau, rng):
    """Monte Carlo acceptance frequencies for each M in MS.

    prover_type is "honest" or "forger". Returns two lists (one value per M):
    the acceptance frequency under "all pass" and under the threshold rule.
    """
    freq_all = []
    freq_tau = []
    for M in MS:
        n_all = 0
        n_tau = 0
        for _ in range(TRIALS):
            qpuf = QPUF(D, rng)
            records = enroll(qpuf, M, rng)
            if prover_type == "honest":
                prover = HonestProver(qpuf, p)
            else:
                prover = HaarForger(D, rng)
            passes = verify(prover, records, rng)
            n_all += accept_all(passes, M)
            n_tau += accept_threshold(passes, M, tau)
        freq_all.append(n_all / TRIALS)
        freq_tau.append(n_tau / TRIALS)
    return freq_all, freq_tau


def error_bar(freq):
    """Binomial standard error of a list of frequencies."""
    f = np.array(freq)
    return np.sqrt(f * (1 - f) / TRIALS)


def main():
    rng = np.random.default_rng(SEED)

    # Threshold halfway between the forger and the honest prover at p = 0.1.
    tau = (q_forger(D) + q_honest(0.1, D)) / 2
    print(f"D = {D}, q_forger = {q_forger(D):.4f}, tau = {tau:.4f}")
    for p in PS:
        print(f"  p = {p}: q_honest = {q_honest(p, D):.4f}")

    M_dense = np.arange(1, MS[-1] + 1)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))

    # One entry per curve: (label, prover type, p, per-test pass probability)
    curves = [(f"honest, p = {p}", "honest", p, q_honest(p, D)) for p in PS]
    curves.append(("forger (Haar)", "forger", 0, q_forger(D)))

    for i, (label, prover_type, p, q) in enumerate(curves):
        color = f"C{i}"
        freq_all, freq_tau = simulate(prover_type, p, tau, rng)

        # Left panel: all M pass (log scale; zero frequencies cannot be shown)
        line_all = [prob_all_pass(q, M) for M in M_dense]
        ax1.plot(M_dense, line_all, color=color, label=label)
        for M, f, e in zip(MS, freq_all, error_bar(freq_all)):
            if f > 0:
                ax1.errorbar(M, f, yerr=e, fmt="o", color=color, markersize=4)

        # Right panel: threshold rule
        line_tau = [prob_at_least(q, M, tau) for M in M_dense]
        ax2.plot(M_dense, line_tau, color=color, label=label)
        ax2.errorbar(MS, freq_tau, yerr=error_bar(freq_tau), fmt="o", color=color, markersize=4)

    ax1.set_yscale("log")
    ax1.set_ylim(1e-4, 1.5)
    ax1.set_xlabel("number of swap tests M")
    ax1.set_ylabel("acceptance probability")
    ax1.set_title(f"Rule: all M tests pass (D = {D})")
    ax1.legend(fontsize=8)

    ax2.set_ylim(-0.05, 1.05)
    ax2.set_xlabel("number of swap tests M")
    ax2.set_ylabel("acceptance probability")
    ax2.set_title(f"Rule: pass fraction >= {tau:.3f} (D = {D})")
    ax2.legend(fontsize=8)

    fig.text(0.01, 0.01, f"Lines: analytic. Points: Monte Carlo, {TRIALS} trials, seed {SEED}.", fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    os.makedirs("figures", exist_ok=True)
    fig.savefig("figures/acceptance.png", dpi=150)
    print("Saved figures/acceptance.png")


if __name__ == "__main__":
    main()
