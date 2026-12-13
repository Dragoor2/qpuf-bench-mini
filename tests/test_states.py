import numpy as np
import pytest

from qpuf.states import pure_dm, depolarize, fidelity, is_density_matrix


def random_state(D, rng):
    v = rng.normal(size=D) + 1j * rng.normal(size=D)
    return v / np.linalg.norm(v)


def test_pure_dm_is_valid_pure_state():
    rng = np.random.default_rng(0)
    rho = pure_dm(random_state(4, rng))
    assert is_density_matrix(rho)
    assert np.allclose(rho @ rho, rho)      # pure: rho^2 = rho


def test_pure_dm_rejects_unnormalized_vector():
    with pytest.raises(ValueError):
        pure_dm(np.array([1.0, 1.0]))


def test_depolarize_endpoints():
    rng = np.random.default_rng(1)
    D = 4
    rho = pure_dm(random_state(D, rng))
    assert np.allclose(depolarize(rho, 0), rho)                # p = 0: unchanged
    assert np.allclose(depolarize(rho, 1), np.eye(D) / D)      # p = 1: maximally mixed


def test_depolarize_gives_valid_state_and_lowers_purity():
    rng = np.random.default_rng(2)
    rho = pure_dm(random_state(4, rng))
    purities = []
    for p in [0, 0.1, 0.5, 1]:
        sigma = depolarize(rho, p)
        assert is_density_matrix(sigma)
        purities.append(np.trace(sigma @ sigma).real)
    assert purities == sorted(purities, reverse=True)


def test_depolarize_rejects_bad_p():
    with pytest.raises(ValueError):
        depolarize(np.eye(2) / 2, 1.5)


def test_fidelity_basic_cases():
    rng = np.random.default_rng(3)
    a, b = random_state(4, rng), random_state(4, rng)
    ra, rb = pure_dm(a), pure_dm(b)
    assert np.isclose(fidelity(ra, ra), 1, atol=1e-6)
    assert np.isclose(fidelity(ra, rb), abs(np.vdot(a, b)), atol=1e-6)   # pure states: |<a|b>|
    assert np.isclose(fidelity(ra, rb), fidelity(rb, ra), atol=1e-6)     # symmetric
    e0, e1 = np.array([1, 0]), np.array([0, 1])
    assert np.isclose(fidelity(pure_dm(e0), pure_dm(e1)), 0, atol=1e-6)  # orthogonal


def test_fidelity_matches_depolarizing_overlap():
    # One pure state: F^2 = <psi|sigma|psi> = 1 - p + p/D
    rng = np.random.default_rng(4)
    for D in [2, 4, 8]:
        rho = pure_dm(random_state(D, rng))
        for p in [0.1, 0.5]:
            F = fidelity(rho, depolarize(rho, p))
            assert np.isclose(F ** 2, 1 - p + p / D, atol=1e-6)
