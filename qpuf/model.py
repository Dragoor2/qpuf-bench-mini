import numpy as np
from qpuf.states import pure_dm, depolarize


def haar_unitary(D, rng):
    """Return a Haar-random D x D unitary.

    Parameters
    ----------
    D : int
        Dimension.
    rng : np.random.Generator
        Random generator.

    Returns
    -------
    np.ndarray
        Unitary matrix of shape (D, D).
    """
    Z = (rng.normal(size=(D, D)) + 1j * rng.normal(size=(D, D))) / np.sqrt(2)
    Q, R = np.linalg.qr(Z)
    d = np.diag(R)
    return Q * (d / np.abs(d))


def haar_state(D, rng):
    """Return a Haar-random pure state as a normalized vector of length D.

    Parameters
    ----------
    D : int
        Dimension.
    rng : np.random.Generator
        Random generator.

    Returns
    -------
    np.ndarray
        Complex unit vector of shape (D,).
    """
    v = rng.normal(size=D) + 1j * rng.normal(size=D)
    return v / np.linalg.norm(v)


class QPUF:
    """Ideal (noiseless) QPUF, modelled as a fixed Haar-random unitary U."""

    def __init__(self, D, rng):
        self.D = D
        self.U = haar_unitary(D, rng)

    def evaluate(self, psi):
        """Return the ideal response U|psi> as a vector."""
        return self.U @ psi


class HonestProver:
    """Holder of the genuine device; its fresh responses are depolarized.

    Noise model: depolarizing noise of strength p acts only on the
    prover's fresh response. The verifier's stored reference stays pure.
    """

    def __init__(self, qpuf, p):
        if not 0 <= p <= 1:
            raise ValueError("Probability is out of range")
        self.qpuf = qpuf
        self.p = p

    def respond(self, psi):
        """Return the noisy response to challenge psi as a density matrix."""
        return depolarize(pure_dm(self.qpuf.evaluate(psi)), self.p)
