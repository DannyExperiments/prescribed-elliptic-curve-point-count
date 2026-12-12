# Why choose prescribed point counts?

I screened 35 entries marked unsolved in the [Epoch AI open problems](https://epoch.ai/frontiermath/open-problems) data, across the notability categories, after excluding the dense polynomial problem. The entries below summarize the initial checks and some longer attempts. They range from scale estimates to direct searches. A failed probe here only rules out the particular examples tested.

The prescribed-count challenge stood out because the verifier allows fixing the order and solving one of up to 20 instances. A highly divisible target both makes trial curves more likely to work and turns checking the answer into a short proof. The key was testing the right class of curves cheaply enough.

| Problem | What I checked |
| --- | --- |
| Arithmetic Kakeya | Projection ranks, small repeated slices and a search of paired-tree configurations. No construction below the threshold. |
| Baillie–PSW | Scanned base-two strong pseudoprimes below 500,000 and then tried products with smooth neighboring orders. No joint witness. |
| Class group rank | Estimated the divisibility requirements. For example, 3-rank 16 forces a factor of 43,046,721. |
| Conway 99-graph | Checked doubling-orbit restrictions for cyclic Cayley graphs on 99 vertices. |
| Sensitivity versus degree | Tested compositions and searched for Boolean constructions. The degree-9 composition gives sensitivity 36, exactly at the excluded equality. |
| Diophantine septuple | Searched a rational compatibility graph, then tried a family based on pairwise square averages. |
| Earth and Moon | Tried clique blow-ups and explicit two-layer drawings. A promising 26-vertex obstruction failed the biplanarity test. |
| EFX | Enumerated allocations on small four-agent, eight-good instances. |
| Elliptic-curve discrete log | Estimated the generic square-root search scale near 127 bits of work. |
| **Elliptic curves with a prescribed point count** | **Built the solver, obtained a qualifying local hit and proved its order.** |
| Euler sums of powers | Computed sixth-power residue restrictions modulo 7, 9, 13 and 19. |
| Hall's conjecture | Checked small near-coincidences of squares and cubes. |
| Heesch number | Tested corona extensions and searched compact shapes. Found five layers on a 34-drafter, short of the target. |
| Hirsch conjecture | Computed small dual cyclic-polytope diameters. |
| Jones unknot | Checked the determinant obstruction for two-strand braids. |
| Large Steiner systems | Enumerated small parameter sets passing the divisibility tests for strengths 6 through 9. |
| Leech trees | Checked path-length parity restrictions for sizes 19 through 44. |
| Lonely runner | No failure for ten distinct positive integral speeds drawn from 1 through 16. |
| Matrix multiplication | Checked tensor-square factors and tested rank-reduction searches. |
| Missing Moore graph | Checked the distinct length-two path requirement against commuting generator pairs. |
| No three in line | Compared finite-field parabola sizes with the required density. |
| Numerical semigroups | Tested small generated examples via shortest residue representatives. |
| Pólya Laplacian spectrum | Checked the square eigenvalue ratios numerically. |
| Polynomial minimal surface | Substituted a radial difference-of-squares family into the equation. |
| Prime factorization | Compared the runtime threshold with the baseline. |
| Prime-generating polynomials | Checked the bit cost of a Wilson-theorem witness. Even 180 factorial needs 1,094 bits. |
| Quadratic field class number | Estimated the cost of a direct scan over a 90-bit search range. |
| Ramsey 6,6 | Checked the Paley coloring on 101 vertices and tried to extend the construction. |
| Ramsey book graphs | Reviewed [arXiv 2610.36522](https://arxiv.org/abs/2610.36522) for overlapping prior results. |
| Slice–ribbon | Explored bands and component simplification on the GST diagram. No verified unlink reduction. |
| Small Diophantine equations | Compared the previously resolved cases with the full nine-case requirement. |
| Square class groups | Computed necessary odd class-number divisibility for candidate parameters. |
| Sum of three cubes | Checked a small signed box for 3 and 114 to test direct enumeration. |
| Symplectic ball packing | Compared the volume target at ten balls with the rigid-ball obstruction. |
| Thrackles | Searched for an extra straight edge in convex drawings on five through nine vertices. |
