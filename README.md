# A torsion sieve for elliptic curves with a prescribed point count

[![Repository verification](https://github.com/DannyExperiments/prescribed-elliptic-curve-point-count/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/DannyExperiments/prescribed-elliptic-curve-point-count/actions/workflows/verify.yml)
[![Partial Lean verification](https://github.com/DannyExperiments/prescribed-elliptic-curve-point-count/actions/workflows/lean.yml/badge.svg?branch=main)](https://github.com/DannyExperiments/prescribed-elliptic-curve-point-count/actions/workflows/lean.yml)
[![PDF build](https://github.com/DannyExperiments/prescribed-elliptic-curve-point-count/actions/workflows/pdf.yml/badge.svg?branch=main)](https://github.com/DannyExperiments/prescribed-elliptic-curve-point-count/actions/workflows/pdf.yml)
[![Reserved DOI](https://img.shields.io/badge/DOI%20reserved-10.5281%2Fzenodo.25110507-168276)](https://doi.org/10.5281/zenodo.25110507)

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

## Explore the proof in 3D

[![Sieve on 4,096 consecutive numerators in the first field. The final point has numerator 2,229,249.](visualization/sieve.gif)](visualization/sieve-explorer.zip)

Each dot represents one candidate fraction. After the torsion tests, 151 remain. The line filters retain 20 and ten have a rational testing point. Exactly one of those ten passes the order certificate. The window is centered on the known hit, so its frequency does not measure the global success rate.

[Download the offline explorer (ZIP)](visualization/sieve-explorer.zip) · [HTML source](visualization/index.html) · [Recompute the data](visualization/window.py) · [Animation source](visualization/render.py)

Unzip and open the HTML file, then drag to rotate the grid and use the slider to select a filter.

## Why the proof is short

For each example, the checker starts from a point Q and doubles it until reaching a point with ordinate zero. One further doubling gives the identity. The exact order of Q divides the target N and exceeds the width of the Hasse interval. Only one multiple of that order fits inside the interval, so the curve has exactly N points.

## Reproduce the checks

From the repository root, the following command checks the artifact hashes, both primality and order certificates, and the reconstruction of the curves from the two search logs. It runs offline with Python 3.8 or later and a POSIX shell.

```sh
sh verification/check.sh
```

The [partial Lean formalization](formalization/) checks both modular doubling traces, the arithmetic of the recursive primality certificates and the Hasse-interval uniqueness implication. To rebuild with Lean 4.30.0, run `sh formalization/verify.sh`. The [axiom report](receipts/lean.txt) records the local kernel audit.

The [reproduction guide](REPRODUCIBILITY.md) covers the slower timed experiments and [PDF build](paper/BUILD.md). The [audit](audits/VALIDATION.md) distinguishes the mathematical claims from the timing observations. The [initial screening](evidence/screening.md) records how the problem was selected.

## Citation

DannyExperiments (2026). *A torsion sieve for elliptic curves with a prescribed point count*. Version 1.0.0. Reserved DOI [10.5281/zenodo.25110507](https://doi.org/10.5281/zenodo.25110507). This identifier is reserved for the unpublished Zenodo draft and may not resolve until publication.

[Research disclosure](AI_DISCLOSURE.md) · [Citation metadata](CITATION.cff)
