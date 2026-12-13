from qpuf.model import haar_state
from qpuf.states import pure_dm

class HaarForger:
    """Forger that sends a Haar-random state as a response."""
    def __init__(self, D, rng):
        self.D = D
        self.rng = rng

    def respond(self, psi):
        """Return a Haar-random density matrix."""
        return pure_dm(haar_state(self.D, self.rng))