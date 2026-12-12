# A torsion sieve for elliptic curves with a prescribed point count

**Two 81-bit prime fields, one prescribed order.** The same solver found a qualifying curve in each of two local simulations of Epoch AI's [FrontierMath challenge](https://epoch.ai/frontiermath/open-problems/elliptic-curve-point-count). PARI counted both curves independently. Short point-order certificates prove the counts without rerunning either search.

[Read the paper (PDF)](paper/manuscript.pdf) · [LaTeX source](paper/manuscript.tex) · [Solver](solve.py) · [Proof](proof/PROOF.md) · [Original question](evidence/epoch-problem.md) · [Priority audit](audits/PRIORITY.md)

| Local test | First batch | Second batch |
| --- | ---: | ---: |
| Field prime | 1246400380199855369364361 | 1246400380199720559637093 |
| Bits in the absolute squarefree part of the CM discriminant | 73 | 75 |
| Successful challenge | 5 | 15 |
| Total wall time | 292.0002 s | 561.236 s |
| Witness order | 2⁵⁹ | 2⁶⁰ |
| Evidence | [Certificate](verification/first.py) · [Log](receipts/first-run.txt) | [Certificate](verification/second.py) · [Log](receipts/second-run.txt) |

## What to submit

The complete submission is the single file **[`solve.py`](solve.py)**. Request **fixed N = 1246400380200370128814080**. Leave `p` and `s` unset. Every compatible prime exceeds 2⁸⁰.

The algorithm is probabilistic. The public rule allows up to 20 challenges in 30 minutes and requires one qualifying answer. The local tests used a separately implemented sampler. There is no guarantee on a new batch or a different CPU. Official Epoch evaluation and human review are outstanding. This repository is private.

## Why the proof is short

For each example, the checker starts from a point Q and doubles it until reaching a point with ordinate zero. One further doubling gives the identity. The exact order of Q divides the target N and exceeds the width of the Hasse interval. Only one multiple of that order fits inside the interval, so the curve has exactly N points.

## Reproduce the checks

From the repository root, the following command checks the artifact hashes, both primality and order certificates, and the reconstruction of the curves from the two search logs. It runs offline with Python 3.8 or later and a POSIX shell.

```sh
sh verification/check.sh
```

The [reproduction guide](REPRODUCIBILITY.md) covers the slower timed experiments and [PDF build](paper/BUILD.md). The [audit](audits/VALIDATION.md) distinguishes the mathematical claims from the timing observations. The [initial screening](evidence/screening.md) records how the problem was selected.

[Research disclosure](AI_DISCLOSURE.md) · [Citation metadata](CITATION.cff)
