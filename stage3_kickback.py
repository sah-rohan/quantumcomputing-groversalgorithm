"""
STAGE 3 — Phase kickback (the most important trick in this whole project)
==========================================================================

If you understand this file, the rest of Grover's algorithm will make sense.
If you skip this file, Stage 4 and 5 will feel like magic.

THE PROBLEM GROVER NEEDS TO SOLVE:
Our "oracle" is a function that says "yes, this is the answer" or "no it isn't."
We want the oracle to mark the right answer SOMEHOW so Grover can amplify it.
But measurement destroys superposition. We can't have the oracle just measure
and announce "yes" — that collapses everything and the algorithm dies.

THE SOLUTION: PHASE KICKBACK.
Instead of writing the answer somewhere, the oracle FLIPS THE SIGN of the
amplitude of the right answer. Sign flips are invisible to a single measurement
(probability is amplitude SQUARED, and (-1)^2 = 1), but they cause INTERFERENCE
when combined with other gates. Grover's diffuser uses that interference to
boost the marked answer's amplitude until it dominates.

HOW DO WE FLIP A SIGN WITH A GATE?
Recall:  Z|0> = |0>,   Z|1> = -|1>.
So Z flips the sign of the |1> part of a qubit.

Now suppose we have a "magic" qubit prepared in the state
       |minus> = (|0> - |1>) / sqrt(2)
(which you make by applying X then H to a qubit starting at |0>).

If we have ANOTHER qubit as a "control" and we do a CNOT from it to the magic
qubit, something amazing happens:
   - If control is |0>: magic qubit is untouched. Nothing happens.
   - If control is |1>: magic qubit gets X applied:
       X(|0> - |1>)/sqrt2  =  (|1> - |0>)/sqrt2  =  -(|0> - |1>)/sqrt2  =  -|minus>
     The magic qubit picked up a MINUS SIGN.

That minus sign is technically attached to the whole state, but mathematically
it "looks like" it landed on the CONTROL qubit. So in superposition:
       (|0> + |1>)/sqrt2  control  *  |minus>  target
   becomes
       (|0> - |1>)/sqrt2  control  *  |minus>  target

The target didn't change. The CONTROL picked up a sign flip — but only on its
|1> branch. The "flip" got KICKED BACK from the target onto the control.

THE TAKEAWAY:
If we want our oracle to put a minus sign on the right answer, we don't need
anything fancy. We:
  1. Prepare an extra "output qubit" in |minus>.
  2. Write a normal-looking circuit that FLIPS the output qubit when the input
     is the right answer (just like a classical "is this the answer? if yes,
     flip this bit" function).
  3. Phase kickback automatically puts the minus sign on the right input.
  4. The output qubit comes out unchanged (still |minus>), like nothing happened.

This is the entire reason Grover's algorithm exists. Everything else is just
amplifying that one tiny sign flip into a measurable answer.
"""

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

# Two qubits.
# Qubit 0 = "control" (will be in superposition — pretend it's our search input).
# Qubit 1 = "target" (we'll put it in |minus> so kickback happens).
qc = QuantumCircuit(2)

# --- prepare ---
qc.h(0)              # Qubit 0 into (|0> + |1>) / sqrt(2)
qc.x(1); qc.h(1)     # Qubit 1 into |minus> = (|0> - |1>) / sqrt(2)

print("BEFORE the controlled flip:")
print(Statevector(qc).draw('text'))

# --- the "oracle": flip target if control == 1 ---
qc.cx(0, 1)

print("\nAFTER the controlled flip:")
print(Statevector(qc).draw('text'))

# What to look for in the output:
# Before:  amplitudes on |00>, |01>, |10>, |11> are roughly  (+0.5, -0.5, +0.5, -0.5).
# After:   amplitudes are                                    (+0.5, -0.5, -0.5, +0.5).
# The |1?> branch picked up a sign flip on the control qubit.
# Notice qubit 1 (the target) is still in |minus> — it looks untouched.
# That sign flip on the control is what Grover will exploit.
