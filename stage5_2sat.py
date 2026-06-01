"""
STAGE 5a — Grover with a REAL oracle: a 2-SAT solver
=====================================================

In stage 4 we cheated: the oracle had `target` hardcoded. That's silly — if we
already know the answer, why search? In reality, the oracle is a circuit that
CHECKS A PROPERTY without knowing the answer in advance.

The classic property to check is BOOLEAN SATISFIABILITY (SAT):
Given a formula like   (x0 OR x1) AND (NOT x0 OR x2) AND (NOT x1 OR NOT x2),
find an assignment of true/false to x0, x1, x2 that makes the whole thing true.

Classically: try all 2^n assignments.  Grover: ~ sqrt(2^n) tries.

HOW THE ORACLE WORKS (the real magic of this stage):

Each "clause" is an OR of some variables/negations. For 2-SAT, each clause has
two literals, like (x0 OR x1) or (NOT x0 OR x2).

PER-CLAUSE TRICK:
   (a OR b)  is the same as  NOT(NOT a AND NOT b).
So we can compute a clause's truth into an extra qubit ("clause ancilla") with:
   1. X each variable that appears POSITIVELY (so now we have NOT-of-each-literal).
   2. Toffoli (CCX): set ancilla = AND of the two now-flipped variables.
                     (This ancilla now equals NOT a AND NOT b.)
   3. X the ancilla. Now ancilla = NOT(NOT a AND NOT b) = (a OR b).
   4. Undo step 1 by X'ing the same variables again, putting them back.

After doing this for every clause, we have one ancilla per clause saying
"this clause is satisfied (1) or not (0)."

THEN: AND all those ancillas together into a final "all satisfied" qubit.
We prep that final qubit in |minus> first, so the flip becomes a PHASE FLIP on
the input — phase kickback (Stage 3) in action.

THEN — VERY IMPORTANT — UNCOMPUTE.
We re-run the clause computation. This RESETS all the clause ancillas back to
|0>. Why? Because if the ancillas stay entangled with the variables, Grover's
diffuser breaks. The ancillas would "remember" which variables they came from,
which destroys the clean interference Grover needs. So we must always erase
our scratch work.

This compute / use / uncompute pattern is the heart of writing real quantum
algorithms. Get used to it.
"""

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

# A 2-SAT formula:  (x0 OR x1) AND (NOT x0 OR x2) AND (NOT x1 OR NOT x2)
# Each literal is (variable_index, is_positive).
clauses = [
    [(0, True),  (1, True)],
    [(0, False), (2, True)],
    [(1, False), (2, False)],
]
n_vars = 3
n_clauses = len(clauses)

# Qubit layout (just a mental map of which qubit does what):
#   0..n_vars-1                    : the variable qubits   (our "input")
#   n_vars..n_vars+n_clauses-1     : one ancilla per clause
#   n_vars+n_clauses               : the final "all clauses satisfied?" qubit
total = n_vars + n_clauses + 1
out   = n_vars + n_clauses

def apply_clauses(qc, clauses):
    """Compute each clause's satisfaction into its ancilla qubit.

    Called twice per oracle invocation: once to compute, once to uncompute.
    Running the exact same sequence twice undoes it (because every gate we use
    is its own inverse: X, CCX, etc.).
    """
    for i, clause in enumerate(clauses):
        anc = n_vars + i
        # Flip variables that appear positively so the CCX fires on "all NOTs".
        for var, pos in clause:
            if pos:
                qc.x(var)
        # ancilla = (NOT lit1) AND (NOT lit2)
        qc.ccx(clause[0][0], clause[1][0], anc)
        # ancilla = NOT[(NOT lit1) AND (NOT lit2)]  =  (lit1 OR lit2)
        qc.x(anc)
        # Undo the variable flips so the variable qubits are back to original.
        for var, pos in clause:
            if pos:
                qc.x(var)

def oracle(qc):
    apply_clauses(qc, clauses)                                # compute
    qc.mcx([n_vars + i for i in range(n_clauses)], out)       # AND all clauses
    apply_clauses(qc, clauses)                                # UNCOMPUTE

def diffuser(qc, n):
    qc.h(range(n)); qc.x(range(n))
    qc.h(n - 1); qc.mcx(list(range(n - 1)), n - 1); qc.h(n - 1)
    qc.x(range(n)); qc.h(range(n))

qc = QuantumCircuit(total, n_vars)

# Put the final "all satisfied" qubit into |minus>, so the oracle's flip
# becomes a phase flip on the input variables (phase kickback).
qc.x(out); qc.h(out)

# Equal superposition over all 2^n_vars possible assignments.
qc.h(range(n_vars))

N = 2 ** n_vars
iters = max(1, int(round(np.pi / 4 * np.sqrt(N))))
for _ in range(iters):
    oracle(qc)
    diffuser(qc, n_vars)

# Only measure the variable qubits — the ancillas are scratch space.
qc.measure(range(n_vars), range(n_vars))

counts = AerSimulator().run(qc, shots=2000).result().get_counts()

print("2-SAT formula: (x0 v x1) & (~x0 v x2) & (~x1 v ~x2)")
print(f"Variables: {n_vars}, clauses: {n_clauses}, Grover iterations: {iters}\n")
print("Top measurement results (qiskit prints qubit 0 as the RIGHTMOST bit):")
for bits, c in sorted(counts.items(), key=lambda x: -x[1])[:8]:
    x = [int(b) for b in bits[::-1]]   # reverse so x[0] is qubit 0
    sat = all(any((x[v] if p else 1 - x[v]) for v, p in cl) for cl in clauses)
    marker = "  <-- satisfies the formula" if sat else ""
    print(f"  x={x}  count={c:4d}{marker}")
