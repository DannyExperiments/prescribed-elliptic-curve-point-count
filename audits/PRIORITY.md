# Priority and literature check

Checked on 12 December 2026. The [Epoch problem page](https://epoch.ai/frontiermath/open-problems/elliptic-curve-point-count) showed **Unsolved**. The downloadable metadata also marked the problem unsolved. The public listing and literature searches cannot rule out unpublished work, pending submissions or other independent discoveries.

## Scope of the search

I checked the problem slug and title, and combinations of “FrontierMath”, “elliptic”, “prescribed point count”, “prescribed order”, “prescribed cardinality”, “ECM”, “Suyama” and “torsion” in GitHub repository descriptions and READMEs, arXiv and OpenAlex. The searches found no earlier verified submission meeting this specific timed challenge. This is a bounded search and a record of what was found.

## Closely related techniques

* [Barbulescu et al., Finding ECM-friendly curves through a study of Galois properties](https://arxiv.org/abs/1202.4285) describes the Suyama point relation and enhanced divisibility conditions. These are antecedents of the construction.
* [Sutherland, Constructing elliptic curves over finite fields with prescribed torsion](https://arxiv.org/abs/0811.0296) addresses efficient curve generation with known torsion. The present search still has to find and certify the exact cardinality on a verifier-chosen field.
* [Shparlinski and Sutherland, Finding elliptic curves with a subgroup of prescribed size](https://arxiv.org/abs/1403.7887) targets a subgroup divisibility requirement.
* [Bröker and Stevenhagen, Constructing elliptic curves in almost polynomial time](https://arxiv.org/abs/math/0511729) constructs both a field and a curve given the target order. The field in Epoch's fixed-N option is supplied by the verifier.

The contribution proposed for review is the combination of a fixed highly divisible order, a sieve on small integer linear forms, additional line tests, and a specialized group-exponent search with independently certified hits. The manuscript's theorem is limited to two explicit examples. No priority claim is made for Montgomery arithmetic, the Suyama family, the general idea of using torsion, or Hasse verification.
