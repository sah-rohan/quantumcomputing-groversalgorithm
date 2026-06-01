"""
STAGE 5b — 3-SAT and the real cost of multi-controlled gates
=============================================================

Same algorithm as Stage 5a, but each clause now has THREE literals instead of
two. The only code change: use a 3-controlled X (mcx with 3 controls) instead
of a Toffoli (which is a 2-controlled X).

But there's an important LESSON hiding in that small change:

REAL QUANTUM COMPUTERS DON'T HAVE 3-CONTROLLED GATES.
The actual hardware only knows a few basic operations (typically: single-qubit
rotations + 2-qubit CNOT). Anything fancier — like a 3-controlled X — has to
be COMPILED into a sequence of those basics. That compilation is called
"transpilation."

A 3-controlled X (CCCX) costs about 14 basic gates.
A 4-controlled X costs ~30. A 10-controlled X costs hundreds.

This is why "just add another variable to the SAT problem" is not free: every
new variable usually makes some control list longer, and the gate cost balloons.
Real quantum algorithm research is often about FINDING TRICKS to avoid huge
multi-controlled gates.

We use Qiskit's `transpile` function at the bottom of this file to show you the
difference between the LOGICAL gate count (what we wrote) and the PHYSICAL gate
count (what the hardware would actually run).
"""

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

# A 3-SAT formula over 4 variables.
clauses = [
    [(0, True),  (1, True),  (2, True)],
    [(0, False), (1, True),  (2, True)],
    [(0, True),  (1, False), (2, True)],
    [(0, True),  (1, True),  (2, False)],
    [(0, False), (1, False), (3, True)],
    [(1, False), (2, False), (3, False)],
]
n_vars = 4
n_clauses = len(clauses)

total = n_vars + n_clauses + 1
out   = n_vars + n_clauses

def apply_clauses(qc, clauses):
    """Compute each clause -> its ancilla. Same compute/uncompute pattern as 2-SAT."""
    for i, clause in enumerate(clauses):
        anc = n_vars + i
        for var, pos in clause:
            if pos:
                qc.x(var)
        # 3-controlled X. Qiskit handles the decomposition for us.
        qc.mcx([clause[0][0], clause[1][0], clause[2][0]], anc)
        qc.x(anc)
        for var, pos in clause:
            if pos:
                qc.x(var)

def oracle(qc):
    apply_clauses(qc, clauses)
    qc.mcx([n_vars + i for i in range(n_clauses)], out)
    apply_clauses(qc, clauses)

def diffuser(qc, n):
    qc.h(range(n)); qc.x(range(n))
    qc.h(n - 1); qc.mcx(list(range(n - 1)), n - 1); qc.h(n - 1)
    qc.x(range(n)); qc.h(range(n))

qc = QuantumCircuit(total, n_vars)
qc.x(out); qc.h(out)              # output qubit -> |minus>
qc.h(range(n_vars))               # equal superposition over inputs

N = 2 ** n_vars
iters = max(1, int(round(np.pi / 4 * np.sqrt(N))))
print(f"3-SAT with {n_vars} variables, {n_clauses} clauses.")
print(f"Running {iters} Grover iterations over {N} possible assignments.\n")

for _ in range(iters):
    oracle(qc)
    diffuser(qc, n_vars)

qc.measure(range(n_vars), range(n_vars))

counts = AerSimulator().run(qc, shots=4000).result().get_counts()

print("Top measurement results:")
for bits, c in sorted(counts.items(), key=lambda x: -x[1])[:10]:
    x = [int(b) for b in bits[::-1]]
    sat = all(any((x[v] if p else 1 - x[v]) for v, p in cl) for cl in clauses)
    marker = "  <-- satisfies all clauses" if sat else ""
    print(f"  x={x}  count={c:4d}{marker}")

# --- THE COST LESSON ---
# Compare how many "logical" gates we wrote vs how many "real" gates a hardware
# device would actually run after transpiling to basic CX + single-qubit gates.
print("\n--- Gate cost: what we wrote vs. what real hardware would run ---")
print(f"Logical circuit depth:     {qc.depth()}")
print(f"Logical gate count:        {sum(qc.count_ops().values())}")

# Transpile to the standard basic gate set.
t = transpile(qc, basis_gates=['cx', 'u3'], optimization_level=1)
print(f"Transpiled circuit depth:  {t.depth()}")
print(f"Transpiled gate count:     {sum(t.count_ops().values())}")
print("Notice how every mcx() exploded into dozens of basic gates. This is why")
print("multi-controlled gates are expensive on real quantum hardware.")
