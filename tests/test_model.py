import numpy as np

from qpuf.model import haar_unitary, haar_state, QPUF, HonestProver
from qpuf.states import is_density_matrix


def test_haar_unitary_is_unitary():
    rng = np.random.default_rng(0)
    for D in [2, 4, 8]:
        U = haar_unitary(D, rng)
        assert np.allclose(U.conj().T @ U, np.eye(D), atol=1e-12)


def test_haar_state_is_normalized():
    rng = np.random.default_rng(1)
    assert np.isclose(np.linalg.norm(haar_state(8, rng)), 1)


def test_haar_state_first_moment():
    # Average of |<0|chi>|^2 over Haar states is 1/D
    rng = np.random.default_rng(2)
    D = 4
    values = [abs(haar_state(D, rng)[0]) ** 2 for _ in range(20000)]
    assert abs(np.mean(values) - 1 / D) < 0.01


def test_same_seed_gives_same_device():
    U1 = QPUF(4, np.random.default_rng(42)).U
    U2 = QPUF(4, np.random.default_rng(42)).U
    assert np.allclose(U1, U2)


def test_honest_response_is_valid_state():
    rng = np.random.default_rng(3)
    qpuf = QPUF(4, rng)
    for p in [0, 0.2, 1]:
        rho = HonestProver(qpuf, p).respond(haar_state(4, rng))
        assert is_density_matrix(rho)
