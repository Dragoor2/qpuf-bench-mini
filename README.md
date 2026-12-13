# qpuf-bench-mini

QPUF - Quantum Physically Unclonable Function. Utilizes the randomness inherent to any physical object and encodes it into a unitary $U$. This is essentially the "fingerprint" of the object - unique to it and irreproducible. 
The mathematical model for a QPUF is a **Haar-random** unitary U - a *uniformly* random unitary. Such unitaries get exponentially harder to generate due to requirement of exponentially many gates for a faithful Haar measure, but for this project only a maximum of 3 qubits will be used, so it is computationally feasible.

## Derivations

### Swap-test Probability of Passing

The circuit works as follows: 
- **Setup:** Ancilla state starting at $\lvert 0\rangle$, state $\rho$ representing the correct response, state $\sigma$ representing the prover's response.
- **Gates:** The ancilla gets a Hadamard gate acted on it first, followed by a Controlled SWAP gate connected to $\rho$ and $\sigma$, with another Hadamard gate after. Finally, it gets measured.
- **Passing:** If the result of the measurement is 0, it is a pass. Identical states always pass, but different states might too, with probability below.

The circuit for passing can be described with one Kraus operator $M_{0} = (\langle 0\rvert \otimes I)(H \otimes I)\text{C-SWAP}(H \otimes I)(\lvert 0\rangle \otimes I)$, where $I = I_{A} \otimes I_{B}$ and C-SWAP = $\lvert 0\rangle\langle 0\rvert \otimes I + \lvert 1\rangle\langle 1\rvert \otimes \text{SWAP}$. After simplification, we arrive at $M_{0} = \frac{1}{2} (I + \text{SWAP}) = \Pi_{+}$, the positive projector for SWAP.
Equipped with that, we may find the passing probability with any two (pure or mixed) states $\rho$ and $\sigma$ as $P(\text{pass})=\mathrm{Tr}[\Pi_{+}(\rho \otimes \sigma)] = \frac{1}{2} (1 + \mathrm{Tr}[\rho \sigma])$, where we used the fact that $\mathrm{Tr}[\text{SWAP}(\rho \otimes \sigma)]=\mathrm{Tr}[\rho \sigma]$.

### Depolarizing Overlap

There can always be noise affecting the response, even from an honest prover, so we must account for that via the **Depolarizing Channel**. The definition is simply $\Phi[\rho] = (1-p)\rho + p \frac{I}{D}$, where $D$ is the dimension of the Hilbert space. If p = 1, we naturally get pure noise, and if p = 0 - no noise at all. 
The real answer is known to the verifier, $\rho = \lvert \psi\rangle \langle \psi\rvert$, and the prover must match it. The prover sends out $\rho = \lvert \psi\rangle \langle \psi\rvert$. However, since there is noise, it gets depolarized into $\sigma = \Phi[\rho]$. As such, we get the depolarizing overlap $\langle \psi\rvert \sigma \lvert \psi\rangle=1 - p + \frac{p}{D}$.

### Honest and Forger Pass Rates

In this simulation, the honest prover will be subject to depolarizing noise as established prior, and the forger will simply output a completely Haar-random state. Their probabilities of passing the tests are hence as follows:

- Honest prover passing probability ($q_{h}$) is obtained by plugging the overlap into passing probability: $q_{h} =\frac{1}{2}\left( 2 - p + \frac{p}{D} \right)$
- Forger passing probability ($q_{f}$) is obtained via the expectation value of the forger's state, $E[\lvert X\rangle \langle X\rvert] = \frac{I}{D}$, overlapped with the passing probability: $q_{f}=\frac{1}{2}\left( 1 + \frac{1}{D} \right)$

The implication is then that as the number of qubits (and hence the Hilbert space dimension $D$) increases, the forger's Haar-random guess will tend to being a simple coin flip, so completely random. For an honest prover, the probability of passing also gets worse as *D* increases. The gap between the two closes when $p = 1 \to q_{f} =q_{h}$, i.e. when all that is left from the honest prover's initial response is just noise.

## Modeling

In the simulation, the depolarizing noise acts only on the honest prover's response to the challenge. It does not alter the stored reference. Meanwhile the stored reference itself must be new for each swap test, since the test itself is destructive. That is why for each response state, the verifier must keep a large number of copies to be able to verify the same challenges over and over. This is one of the core problems in practice, as it requires existence of quantum memory or forces repeated enrollment.

The swap-test circuit is idealized - there is no noise on neither the H nor the C-SWAP gates, and all the runs are independent from one another. In practice this is often not the case. One might notice that the sampling in the code is only a Bernoulli distribution instead of the whole circuit. This is nonetheless an exact simulation - one run ends in a single ancilla measurement with two outcomes, so it is Bernoulli; with the parameter of it is given by the probability $\frac{1}{2}(1+\mathrm{Tr}[\rho\sigma])$, eliminating the need for the whole circuit.

The forger in this scenario is the simplest possible idea - an absolutely random guess. In our space, for the guess to be truly random, it must be Haar-random, and that is what is output as a response from the forger for each challenge. Challenges themselves are Haar-random as well, as to not create any bias that an adversary may be able to learn from. And each trial also uses a new QPUF (a Haar-random unitary).

The convention for the Uhlmann fidelity used in code is $F = \mathrm{Tr}\sqrt{\sqrt\rho\,\sigma\sqrt\rho}$, as per Nielsen and Chuang's definition (and also the definition used in Quantum Information course). 

## Results

![Acceptance probability vs number of swap tests](figures/acceptance.png)

The model is done for two cases - forcing all M tests to pass (left) and forcing a certain threshold of tests to pass (right).  The x-axis is the number of swap tests, y-axis the probability of acceptance. The colors indicate the honest provers at different noise levels, except the purple, which marks the forger (i.e. a Haar-random response). The lines are computed exactly. Each swap test passes independently with probability $q_{h}$ or $q_{f}$, so the number of passes is binomial. Hence, all M tests pass with probability $q^M$, and the threshold rule is the binomial tail $\text{Pr}(K \geq \lceil \tau M \rceil)$. The points are computed via Monte Carlo - each point is the fraction of 1000 simulated enroll-then-verify runs that were accepted.

The results show that forcing all M tests to pass makes even the honest provers fail as M grows, unless they have no noise at all, which is something likely impossible in reality. The threshold rule however makes a big difference - by choosing $\tau$ to be right in the middle of $q_f$ and $q_h$ (honest prover with p = 0.1), we get the fraction of M tests to be passed to be $\geq 0.759$, so roughly 3/4 of the tests must pass instead of all. As M increases, the probability of accepting an honest prover then goes to 1, while the forger's goes to 0, which is the ideal scenario. The limiting factor however is the gap used for $\tau$ - as p grows, the gap between $q_{h}$ and $q_{f}$ shrinks, so more tests must be done to ensure the prover passes while the forger does not.

## How to run

Requires Python 3.10 or newer. From the repository root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python -m scripts.plotting   # reproduces figures/acceptance.png (about a minute)
python -m pytest             # runs the tests in tests/
```

Run both commands from the repository root, not from inside `scripts/` or `tests/`, so that the `qpuf` package is found. The random seed is fixed (`SEED` in `scripts/plotting.py`), so the figure is reproduced the same way every time.

Code map:

| File | Contents |
|---|---|
| `qpuf/states.py` | Density matrices, depolarizing channel, Uhlmann fidelity, validity check |
| `qpuf/model.py` | Haar-random unitaries and states, the QPUF device, the honest (noisy) prover |
| `qpuf/verification.py` | Swap-test probability and sampling, enrollment, verification, acceptance rules |
| `qpuf/adversary.py` | Haar-random forger (no knowledge of $U$) |
| `scripts/plotting.py` | Monte Carlo experiment, analytic curves, figure |
| `tests/` | Unit tests for the modules above (`pytest`) |
