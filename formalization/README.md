# Partial Lean verification

This directory uses Lean 4.30.0 with its standard library. It has no Mathlib dependency. Run `sh formalization/verify.sh` from the repository root with the pinned toolchain available through elan or on PATH. The script builds both modules, replays them with `leanchecker`, and prints the axiom dependencies. The [recorded local output](../receipts/lean.txt) comes from that command.

## What the kernel checks

* [PointCount.lean](PointCount.lean) proves a general uniqueness lemma for two multiples in a sufficiently narrow interval. For each example it proves that **any** natural number in the corresponding Hasse interval and divisible by the indicated power of two equals the target.
* The same module checks both points on the Weierstrass equations, the nonsingularity residues, prime-size inequalities, discriminant identities, squarefree-part size bounds and complete projective doubling traces. The recurrence uses the abscissa formula in Proposition 3 of the paper. It checks every finite denominator, the two last finite abscissas and the final pair with zero denominator and nonzero numerator.
* [Lucas.lean](Lucas.lean) verifies the complete arithmetic of the recursive prime witnesses, including predecessor factorizations, modular exponentiations and greatest common divisors. The exponentiation uses 81 rounds and the code checks the bound on every input. It also checks the distinct factors of the two asserted squarefree parts.
* All concrete computations use `decide +kernel`. There is no `native_decide`, no admitted proof and no custom axiom. [Audit.lean](Audit.lean) prints the dependencies of the seven theorems.

## Boundary

The mathematical interpretation of the Lucas checks as primality, the group-law interpretation of the doubling identities, Lagrange's theorem in this application and Hasse's theorem are supplied by the [paper](../paper/manuscript.pdf). The Lean count theorems take the interval and divisibility properties as hypotheses. These files do not formalize the full elliptic-curve theory, program correctness, search heuristics or timing.
