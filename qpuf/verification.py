import numpy as np

from qpuf.model import haar_state
from qpuf.states import pure_dm


def swap_pass_prob(rho, sigma):
    """Return the probability that a swap test on rho and sigma passes.

    Pass means the ancilla is measured in |0>. The result is linear in
    Tr(rho sigma), so it holds for mixed states as well as pure ones.
    """
    return (1 + np.trace(rho @ sigma).real) / 2


def swap_test(rho, sigma, rng):
    """Simulate one swap test; return True if it passes.

    The outcome is a Bernoulli draw with probability swap_pass_prob,
    which has the same distribution as running the circuit.
    """
    return rng.random() < swap_pass_prob(rho, sigma)


def swap_tests(rho, sigma, M, rng):
    """Simulate M independent swap tests; return the number of passes."""
    return int(np.sum(rng.random(M) < swap_pass_prob(rho, sigma)))


def enroll(qpuf, M, rng):
    """Create M Haar-random challenges and store their ideal responses.

    Returns a list of (challenge vector, reference density matrix) pairs.
    The references are pure: noise acts only on the prover's fresh
    responses during verification.
    """
    records = []
    for _ in range(M):
        challenge = haar_state(qpuf.D, rng)
        records.append((challenge, pure_dm(qpuf.evaluate(challenge))))
    return records


def verify(prover, records, rng):
    """Run one swap test per enrolled challenge; return the pass count.

    The prover can be honest or a forger: anything with a method
    respond(psi) that returns a density matrix.
    """
    passes = 0
    for challenge, reference in records:
        passes += swap_test(prover.respond(challenge), reference, rng)
    return passes


def accept_all(passes, M):
    """Acceptance rule: accept only if all M tests pass."""
    return passes == M


def accept_threshold(passes, M, tau):
    """Acceptance rule: accept if the pass fraction is at least tau."""
    return passes >= tau * M
