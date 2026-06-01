"""
STAGE 2 — Multiple qubits and entanglement
===========================================

GOAL: Make a "Bell pair" — two qubits that always give the SAME answer when
measured, even though neither one was decided in advance. This is entanglement.

MULTIPLE QUBITS:
With 2 qubits there are 4 possible states: |00>, |01>, |10>, |11>.
With 3 qubits there are 8: |000>, |001>, ..., |111>.
With n qubits there are 2^n states. EACH has its own amplitude.

THIS IS WHY QUANTUM COMPUTERS ARE POTENTIALLY POWERFUL:
A 50-qubit register holds 2^50 = ~1 quadrillion amplitudes at once.
Classical computers can't even write that vector down. Quantum hardware can
manipulate all of them at the same time with a few gates.

NEW GATE — CX (controlled-NOT, also called CNOT):
Takes a "control" qubit and a "target" qubit.
   If control is |0>, do nothing.
   If control is |1>, flip the target (apply X to it).
Looks boring. But if the control is in SUPERPOSITION, the result is weird:
both branches of reality happen at once, and the two qubits become linked.

THE BELL PAIR RECIPE:
1. Start with two qubits, both |0>. State = |00>.
2. Apply H to qubit 0.  Now qubit 0 is (|0>+|1>)/sqrt(2). State = (|00>+|10>)/sqrt(2).
3. Apply CX from qubit 0 to qubit 1.
      - The |00> part: control is 0, target stays 0. -> still |00>.
      - The |10> part: control is 1, target flips.  -> becomes |11>.
   Final state: (|00> + |11>) / sqrt(2).

Now if you measure: you get 00 or 11, each with 50% probability.
You NEVER get 01 or 10. The two qubits' results are perfectly correlated.

The freaky part: before measuring, neither qubit "was" 0 or 1. The COMBINED
state is what existed. Measuring one instantly tells you what the other will
do, even if you separate them by miles. This is what Einstein called "spooky
action at a distance." It's real, it's been verified in labs, and it's how
quantum computers can do things classical ones can't.
"""

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# 2 qubits, 2 classical bits (one for each measurement).
qc = QuantumCircuit(2, 2)

qc.h(0)         # Put qubit 0 into superposition.
qc.cx(0, 1)     # Entangle: flip qubit 1 if qubit 0 is 1.

qc.measure([0, 1], [0, 1])   # Measure both, store in classical bits.

result = AerSimulator().run(qc, shots=1000).result()

print("Bell pair, 1000 shots:")
print(result.get_counts())
# Expect: {'00': ~500, '11': ~500}.  NEVER '01' or '10'.

# --- TRY THIS ---
# 1. Remove the cx. You'll get all four outcomes 00/01/10/11 roughly equally.
#    The qubits are independent again — no entanglement.
# 2. Add qc.x(0) BEFORE the h. Now you get {'01': ~500, '10': ~500}.
#    The qubits are still entangled but anti-correlated.
