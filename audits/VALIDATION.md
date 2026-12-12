# Validation and limits

| Claim | Evidence |
| --- | --- |
| Two prime fields above 2⁸⁰ | The two recursive prime certificates in [verification](../verification/) check all prime factorizations by integer arithmetic. |
| Correct curve cardinalities | [First witness](../verification/first.py) of order 2⁵⁹ and [second witness](../verification/second.py) of order 2⁶⁰, plus separately computed PARI counts. |
| Rational 3- and 4-torsion | The [SageMath audit](../verification/sage_audit.py) counts 9 and 16 rational torsion points respectively on each curve, including the identity. [Output](../receipts/sage-first.txt). |
| A single unchanged solver | SHA-256 `e747467098982c41fe55b3e32b1012c1368973569995af3993a7c23b54a75ef0`. The second batch seed is derived from this digest. |
| Local compliance with the public scoring rule | [Batch 1](../receipts/first-run.txt) and [batch 2](../receipts/second-run.txt). The earlier trial curves in each batch are misses. |
| Search outputs match the manuscript | [Reconstruction](../verification/reconstruct.py) re-evaluates the filters and witnesses from the search fractions. |
| Reproduction under SageMath 10.7 | [First replay](../receipts/sage-first.txt) and [second replay](../receipts/sage-second.txt). All twenty attempted inputs, answers and counts agree with the original batches. |
| Official evaluation | Outstanding. Nothing was sent to Epoch. |

## Development checks

A preliminary version using a smaller set of character tests completed 10,295,028,736 trials in 1,730 seconds without a hit. Its log is in [receipts](../receipts/prototype.txt). It overlapped part of the final testing. The two completed solver runs found hits after 1,038,397,440 and 2,903,284,736 native trials. Comparing these individual runs does not give a success probability or a controlled speedup measurement.

The affine proof checker was tested against PARI, including 15 smaller positive examples. During development a scalar buffer-size mismatch was corrected and the address-sanitizer check repeated. A separately written Python ladder agreed with the tested native arithmetic on 1,382 sampled outputs from scalar and vector routines across all four prime residue classes modulo 12. Both routines detected the first winning parameter pair in isolated tests. The [negative controls](../verification/negative_controls.py) check that both proofs reject changes to the curve, witness, order, modulus, target, factorization or primality data.

PARI supplied the original independent counts. SageMath also checked the orders and torsion. SageMath can use PARI internally, so the two software checks may share a counting algorithm. This validation was conducted by the same AI session that developed the method. Epoch may use a different prime sampler, Sage runtime, hardware, compilation policy or clock.
