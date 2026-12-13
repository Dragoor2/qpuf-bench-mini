# qpuf-bench-mini

QPUF - Quantum Physically Unclonable Function. Utilizes the randomness inherent to any physical object and encodes it into a unitary $U$. This is essentially the "fingerprint" of the object - unique to it and irreproducible. 
The mathematical model for a QPUF is a **Haar-random** unitary U - a unitary that is not skewed to any measure, i.e. completely random. Such unitaries get exponentially harder to generate due to complexity of the Haar measure, but for this project only a maximum of 3 qubits will be used, so it is computationally feasible.