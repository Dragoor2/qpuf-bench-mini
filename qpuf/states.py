import numpy as np
import scipy as sp

def pure_dm(psi):
    """Return a pure density matrix.

            Parameters
            ----------
            psi : np.ndarray
                Complex normalized vector.

            Returns
            -------
            np.ndarray
                Pure density matrix.
            """
    if np.isclose(np.linalg.norm(psi), 1):
        return np.outer(psi, psi.conj())
    else:
        raise ValueError("Unnormalized state")


def depolarize(rho, p):
    """Return a depolarized density matrix.

        Parameters
        ----------
        rho : np.ndarray
            Density matrix.
        p : number between 0 and 1
            probability of depolarization.

        Returns
        -------
        np.ndarray
            Depolarized density matrix.
        """
    if p >= 0 and p <= 1:
        return (1-p)*rho + p*np.identity(rho.shape[0])/rho.shape[0]
    else:
        raise ValueError("Probability is out of range")


def fidelity(rho, sigma):
    """Return the Nielsen-Chuang fidelity between two states.

        Parameters
        ----------
        rho, sigma : np.ndarray
            Density matrices of equal dimensions.

        Returns
        -------
        float
            Value in [0, 1].
        """
    return np.clip(np.trace(sp.linalg.sqrtm(sp.linalg.sqrtm(rho)@sigma@sp.linalg.sqrtm(rho))).real, 0, 1)


def is_density_matrix(rho, tol=1e-10):
    """Return a confirmation that a matrix is density matrix.

            Parameters
            ----------
            rho : np.ndarray
                Matrix being checked.
            tol : number
                Tolerance for eigenvalue positivity.

            Returns
            -------
            Boolean
                Whether the matrix is density matrix.
            """
    tr = bool(np.isclose(np.trace(rho), 1))
    herm = bool(np.allclose(rho, rho.conj().T))
    pos = bool(np.all(np.linalg.eigvalsh(rho) >= -tol))
    return tr and herm and pos
