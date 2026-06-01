"""
STAGE 1 — Qubits, superposition, measurement
=============================================

GOAL: Build a "quantum coin." Flip it 1000 times. Get about 500 heads / 500 tails.

WHAT'S A QUBIT?
A classical bit is 0 or 1.
A qubit is a little arrow that can point partly at "0" and partly at "1" at the same time.
We write this as:    alpha * |0>  +  beta * |1>
   - |0> and |1> are the two basic directions ("ket 0" and "ket 1")
   - alpha and beta are numbers called AMPLITUDES
   - probability of measuring 0 = |alpha|^2
   - probability of measuring 1 = |beta|^2
   - the probabilities have to add to 1

WHAT'S A GATE?
A gate is a rotation of the qubit's arrow. The three we care about here:

   X gate:  swaps |0> and |1>.   (Like a classical NOT.)
   H gate:  the Hadamard. Turns |0> into an EQUAL MIX of |0> and |1>.
            This is how we create "true 50/50 randomness" on a quantum computer.
   Z gate:  flips the sign of the |1> part. (Doesn't matter yet — you'll see
            why it matters in Stage 3.)

WHAT'S MEASUREMENT?
You read the qubit. The arrow collapses to either 0 or 1.
After you measure, the qubit is just a classical bit — the "quantum" is gone.

THIS PROGRAM:
1. Make 1 qubit (starts as |0>).
2. Apply H to it.  -> Now it's (|0> + |1>) / sqrt(2). 50/50 superposition.
3. Measure. Get 0 or 1 with equal probability.
4. Do this 1000 times ("shots") and count results.
"""

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# Create a circuit with 1 qubit and 1 classical bit (to store the measurement).
qc = QuantumCircuit(1, 1)

# Put the qubit into a 50/50 superposition.
qc.h(0)

# Measure qubit 0 and write the result into classical bit 0.
qc.measure(0, 0)

# AerSimulator is a fake quantum computer that runs on your laptop.
# "shots=1000" means: run the whole circuit 1000 times.
result = AerSimulator().run(qc, shots=1000).result()

print("Quantum coin flip, 1000 shots:")
print(result.get_counts())   # Expect something like {'0': ~500, '1': ~500}

# --- TRY THIS ---
# 1. Comment out qc.h(0). The qubit stays at |0>. You'll get all 0s.
# 2. Replace qc.h(0) with qc.x(0). The qubit flips to |1>. You'll get all 1s.
# 3. Try qc.h(0) followed by qc.h(0). Two H's cancel out! You get all 0s again.
#    (This is the first hint that quantum gates aren't like classical ones.)
