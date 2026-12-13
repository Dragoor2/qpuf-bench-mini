import numpy as np

from qpuf.model import QPUF, HonestProver, haar_state
from qpuf.adversary import HaarForger
from qpuf.states import pure_dm
from qpuf.verification import (swap_pass_prob, swap_tests, enroll, verify,
                               accept_all, accept_threshold)


def test_swap_pass_prob_identical_and_orthogonal():
    e0, e1 = pure_dm(np.array([1, 0])), pure_dm(np.array([0, 1]))
    assert np.isclose(swap_pass_prob(e0, e0), 1)
    assert np.isclose(swap_pass_prob(e0, e1), 0.5)


def test_swap_pass_prob_is_symmetric_and_in_range():
    rng = np.random.default_rng(0)
    a, b = pure_dm(haar_state(4, rng)), pure_dm(haar_state(4, rng))
    q = swap_pass_prob(a, b)
    assert 0 <= q <= 1
    assert np.isclose(q, swap_pass_prob(b, a))


def test_sampled_pass_rate_matches_formula():
    rng = np.random.default_rng(1)
    a, b = pure_dm(haar_state(4, rng)), pure_dm(haar_state(4, rng))
    q = swap_pass_prob(a, b)
    M = 20000
    rate = swap_tests(a, b, M, rng) / M
    std_err = np.sqrt(q * (1 - q) / M)
    assert abs(rate - q) < 4 * std_err


def test_honest_noiseless_prover_always_passes():
    rng = np.random.default_rng(2)
    qpuf = QPUF(4, rng)
    records = enroll(qpuf, 50, rng)
    assert verify(HonestProver(qpuf, 0), records, rng) == 50


def test_honest_and_forger_rates_match_derivations():
    rng = np.random.default_rng(3)
    D, p, M = 4, 0.2, 4000
    qpuf = QPUF(D, rng)
    records = enroll(qpuf, M, rng)
    q_h = (2 - p + p / D) / 2
    q_f = (1 + 1 / D) / 2
    rate_h = verify(HonestProver(qpuf, p), records, rng) / M
    rate_f = verify(HaarForger(D, rng), records, rng) / M
    assert abs(rate_h - q_h) < 4 * np.sqrt(q_h * (1 - q_h) / M)
    assert abs(rate_f - q_f) < 4 * np.sqrt(q_f * (1 - q_f) / M)


def test_acceptance_rules():
    assert accept_all(10, 10)
    assert not accept_all(9, 10)
    assert accept_threshold(8, 10, 0.8)
    assert not accept_threshold(7, 10, 0.8)
