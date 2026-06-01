# Grover's Algorithm — Learn Quantum Computing By Building It

## Setup

```bash
pip install -r requirements.txt
```

Then run the files in order:

```bash
python stage1_coin.py
python stage2_bell.py
python stage3_kickback.py
python stage4_grover.py
python stage5_2sat.py
python stage5b_3sat.py
```

## The one idea behind everything

A **classical bit** is either 0 or 1. A **qubit** is a little arrow (a 2D vector)
that can point partly at 0 and partly at 1 at the same time. The amounts it points
at 0 and 1 are called **amplitudes** — they are numbers (can be negative or even complex).

When you **measure** a qubit, the arrow collapses to either 0 or 1.
The probability of getting 1 is `(amplitude of 1)²`. Same for 0.

A **quantum gate** is just a rotation of that arrow. We use gates to push the arrow
around until the "answer" we want has a big amplitude. Then we measure, and we
almost always get the answer.

That's it. That's the whole game. Grover's algorithm is a clever way to rotate
the arrow so the answer to a search problem ends up with a big amplitude.

## The five stages

| Stage | File | What you learn |
|-------|------|---------------|
| 1 | `stage1_coin.py` | qubits, superposition, measurement |
| 2 | `stage2_bell.py` | multi-qubit states, entanglement |
| 3 | `stage3_kickback.py` | **phase kickback** — the trick oracles use |
| 4 | `stage4_grover.py` | Grover's algorithm with a hardcoded target |
| 5a | `stage5_2sat.py` | Grover with a real oracle — solves 2-SAT |
| 5b | `stage5b_3sat.py` | scale up to 3-SAT, see the cost of big gates |

Read the comments at the top of each file — they explain that stage's idea
in plain English, then the code shows it.
