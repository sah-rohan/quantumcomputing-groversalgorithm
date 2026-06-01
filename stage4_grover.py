"""
STAGE 4 — Grover's algorithm with a hardcoded target
=====================================================

GOAL: Search a "database" of 16 items for one specific item, using quantum.
Classically this takes 16 tries in the worst case. Grover does it in ~4.

THE SETUP:
- We have n = 4 qubits, so 2^n = 16 possible bit patterns (0000 through 1111).
- Each pattern is one "item" in the database.
- We want to find a specific item, say target = 11 (binary 1011).

THE BIG IDEA:
1. Put all 16 items in equal superposition at once. Every amplitude = 1/sqrt(16) = 0.25.
2. Repeat (oracle + diffuser) about (pi/4)*sqrt(N) times — for N=16, that's 3.
3. Measure. You almost certainly get 1011.

THE TWO PIECES:

ORACLE
------
Flips the sign of the target's amplitude.  All 16 amplitudes were +0.25;
after the oracle, 15 are still +0.25 and the target is -0.25.
We build it with phase kickback (Stage 3) plus a multi-controlled gate:
  - Put a "helper qubit" in |minus>.
  - Use a multi-controlled X (MCX) that fires when the inputs equal the target.
  - The sign flip kicks back onto the input bits.
For a binary pattern like 1011, MCX naturally fires when all controls are 1.
Our target has some 0 bits, so we put X gates around those control lines —
turning them into 1s for the duration of the gate, then flipping back.

DIFFUSER ("inversion about the mean")
-------------------------------------
Computes the average of all amplitudes, then reflects every amplitude across
that average. After the oracle, the target was below average (it was negative).
After diffusion, it jumps to FAR above average. The other amplitudes shrink
slightly. After several rounds, the target's amplitude approaches 1.

The diffuser is a magic 5-step sandwich:
   H on all qubits, then X on all, then a multi-controlled Z, then X on all,
   then H on all.
You don't need to derive it. Just trust: that sandwich = "reflect about average."

WHY DON'T WE JUST DO IT FOREVER?
The state is rotating in a circle in some abstract 2D space. After ~(pi/4)*sqrt(N)
rounds the target's amplitude peaks. If you do too many, it ROTATES PAST the
target and starts shrinking again. Counterintuitive but real.
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

n = 4              # 4 qubits = 16 possible patterns
target = 11        # we're searching for binary 1011
N = 2 ** n
iterations = int(round(np.pi / 4 * np.sqrt(N)))   # ~3 for N=16

def oracle(qc, target, n):
    """Flip the sign of |target>. Done via phase kickback + multi-controlled X.

    A plain MCX with n-1 controls and 1 target flips the target when ALL controls
    are 1. We want it to fire when the inputs equal `target` (which has some 0 bits),
    so we wrap X gates around the 0-bit positions to "invert" them temporarily.
    """
    bits = format(target, f'0{n}b')[::-1]   # qubit 0 is the LOWEST bit
    for i, b in enumerate(bits):
        if b == '0':
            qc.x(i)
    # MCZ via H-MCX-H sandwich.  MCZ flips sign of |11...1>; combined with the
    # X wrapping it flips the sign of |target>.
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)
    for i, b in enumerate(bits):
        if b == '0':
            qc.x(i)

def diffuser(qc, n):
    """Reflect all amplitudes about their average. The "amplifier" half of Grover."""
    qc.h(range(n))
    qc.x(range(n))
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)
    qc.x(range(n))
    qc.h(range(n))

qc = QuantumCircuit(n, n)

# Step 1: equal superposition of all 16 patterns.
qc.h(range(n))

# Step 2: Grover iterations.
for _ in range(iterations):
    oracle(qc, target, n)
    diffuser(qc, n)

# Step 3: measure.
qc.measure(range(n), range(n))

result = AerSimulator().run(qc, shots=1024).result()
counts = result.get_counts()

target_bits = format(target, f'0{n}b')
print(f"Searching for target = {target}  (binary {target_bits})")
print(f"Using {iterations} Grover iterations.\n")
print("Measurement results (1024 shots):")
for bits, c in sorted(counts.items(), key=lambda x: -x[1])[:8]:
    marker = "  <-- TARGET" if bits == target_bits else ""
    print(f"  {bits}  count={c:4d}{marker}")

# --- TRY THIS ---
# 1. Change `target` to any number 0..15. Same code, different answer found.
# 2. Set `iterations = 1`. You'll get the target sometimes but lots of noise.
# 3. Set `iterations = 10` (way too many). Watch the success rate DROP.
#    This is the "over-rotation" effect — more is not better.
