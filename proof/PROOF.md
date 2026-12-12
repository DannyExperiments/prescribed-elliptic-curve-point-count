# A search for an elliptic curve with a specified number of points

This is a fixed-cardinality search for Epoch AI's [Elliptic Curves with Prescribed Number of Points](https://epoch.ai/frontiermath/open-problems/elliptic-curve-point-count). It uses the fixed-cardinality option.

**The entire submission is `solve.py`.** Request only

$$
 N=1246400380200370128814080=2^{63}\cdot135135
  =2^{63}\cdot 3^3\cdot5\cdot7\cdot11\cdot13.
$$

Leave the prime and its bit size unspecified. The verifier chooses the prime. The Hasse condition is equivalent to $|p-(N+1)|<2\sqrt{N}$, so **every** compatible prime is strictly between $2^{80}$ and $2^{81}$. The code receives two decimal arguments and prints five Weierstrass coefficients. No test prime or precomputed answer occurs in the solver.

## What is being tested

Epoch allows up to 20 successive challenges in 30 minutes. A single correct answer above the size threshold qualifies. This is a probabilistic algorithm for those rules. A missed challenge returns a nonsingular trial curve and announces the miss on stderr. Only a hit with a proof gets the certified message. The score can vary between batches and machines. There is no claim of a general fast inverse point-count algorithm.

The search combines a torsion-rich family, a sieve on short integer linear forms, and a group-exponent test specialized to the chosen cardinality. It needs no Hilbert class polynomial. The verification of a hit uses neither the heuristic density estimate nor the torsion calculations below.

## How to check an answer

The returned model has the form $C:Y^2=X^3+aX^2+bX$. For a nonsingular model the solver constructs a point $P_0$, sets $Q=[135135]P_0$, and doubles $Q$ to the identity. If this first happens after $k$ doublings then $Q$ has exact order $m=2^k$. The solver requires

$$
   m\mid N,\qquad m^2>16p,\qquad (p+1-N)^2<4p.
$$

By Lagrange, $m$ divides $\#C(\mathbb F_p)$. By Hasse this number belongs to an interval containing $N$ and of width $4\sqrt p<m$. That interval contains at most one multiple of $m$. This proves $\#C(\mathbb F_p)=N$.

The standalone sample proof uses just a point $Q$ and successive affine doublings. It also certifies primality, using complete factorizations of $q-1$ and primitive-element witnesses recursively down to 2. No elliptic-curve library or compiler is needed to check it.

## Family and sieve

All identities below are over $\mathbb F_p$. Write

$$
 A_{24}=\frac{(1-w)^3(3w+1)}{16w^3},\quad
 A=4A_{24}-2,\quad a=Aw,\quad b=w^2.
$$

This gives the Montgomery equation $wy^2=x^3+Ax^2+x$ via $X=wx$, $Y=w^2y$. The discriminant of $C$ is

$$
 \Delta=16w^6(A^2-4)=(1-w^2)^3(1-9w^2).
$$

Use $w=i/(3q)$ with $q$ prime and $0<i<q$. These are distinct small fractions as $q$ and $i$ vary, even after reduction modulo the large prime. Their denominators and the factors of $\Delta$ are nonzero. The useful condition for the testing point $P_0$ is particularly cheap. At $X=w^4$ the right side is

$$
 \frac{w^6(w^2-1)^2(4w^2+5)}4 .
$$

Thus for $j=3q$ a Jacobi-symbol computation on the small integer $4i^2+5j^2$ tells us whether the point is rational. This is the Suyama relation $x_\infty=x_3^3$ in Montgomery coordinates. We use the relation over the finite field directly.

### Guaranteed divisibility

* The point $W=(w^2,w(w^2-1)/2)$ has order 3. Indeed the 3-division polynomial $3X^4+4aX^3+6bX^2-b^2$ vanishes at $X=w^2$ and the ordinate is nonzero.
* The four points above $X=\pm w$ double to $T=(0,0)$. Their ordinates are rational if $(1-w)(1+3w)$ and $(1+w)(1-3w)$ are squares, as seen by substituting in $C$. We impose both conditions. The four halves differ by all of $C[2]$, so the group contains $C[2]$ and an element of order 4. Its cardinality is divisible by 24.
* For $p\equiv1\pmod4$ impose that $\Delta$ is a fourth power. If $0,e,f$ are the roots of the cubic, $-e$ and $-f$ are squares because $T$ is divisible by 2. Here we use the usual halving criterion on a split cubic, which says a point is twice a rational point exactly when its abscissa minus each root is a square, allowing zero. Now $-1$ is square and $(e-f)^2=\Delta/(16w^4)$ is a fourth power. Thus $e-f$ is square, so all three nonzero 2-torsion points can be halved. The full $C[4]$ is rational.
* For $p\equiv1\pmod3$ require $1-9w^2$ to be a cube. Then $\Delta$ is a cube. Frobenius on $C[3]$ has a fixed nonzero vector and determinant 1, so it is the identity or has order 3. In short form $y^2=x^3+ux+v$ the monic 3-division polynomial is $x^4+2ux^2+4vx-u^2/3$. Its cubic resolvent, using the pair sums of products of roots and shifting the variable by $2u/3$, is $z^3+\Delta/27$. This splits with distinct roots. Thus Frobenius fixes all three partitions of the four torsion lines into pairs. An element of order 3 would act as a 3-cycle on the four lines and on their pair partitions. Hence the full $C[3]$ is rational.

In particular for $p\equiv1\pmod{12}$ every retained group contains $C[12]$ and its order is divisible by 144. If a finite abelian group of order $N$ contains a copy of $(\mathbb Z/d)^2$, then its exponent divides $N/d$. This follows by passing to the quotient by that subgroup, of order $N/d^2$, and then multiplying by $d$. We take $d=\gcd(12,p-1)$, so a candidate of the required cardinality must satisfy $[N/d]P_0=O$.

### Additional filters and priority

There are two selective filters. They discard some potential answers to raise the expected density in the remaining search.

* With rational $C[4]$, prefer $w$ square.
* With rational $C[3]$, prefer $w(1-w^2)$ a cube when $p\not\equiv1\pmod9$ and a noncube otherwise.

Here is the motivation. If Frobenius $F$ fixes $C[r]$ for $r=4$ or $3$, consider the map $M=(F-I)/r$ modulo $\ell=2$ or $3$, respectively, on the corresponding Tate module. The determinant is $\#C(\mathbb F_p)/r^2$ and the trace is $(p-1)/r-r\det M$. At the target order the determinant vanishes modulo $\ell$. The tests above look for invariant lines of this small matrix.

For $r=4$ take a half $S$ of $T$ with abscissa $w$. The quadratic descent pairing of $T$ with $S$ is the square class of $w$, using the function $X$ with divisor $2[T]-2[O]$. For $r=3$ use $W$ and $-W$. A flex tangent at $W$ has divisor $3[W]-3[O]$ and evaluates at $-W$ to $\pm w(w^2-1)$ with the usual normalization. By the Kummer description of the Tate pairing, triviality means that the Frobenius difference of an $\ell$-division point of $S$ or $-W$ is orthogonal to $T$ or $W$ under the Weil pairing. This says precisely that the corresponding line is invariant under $M$.

For example, if $p\equiv1\pmod3$ but $p\not\equiv1\pmod9$, the target matrix modulo 3 has nonzero trace and determinant zero. It fixes two of four lines. If $p\equiv1\pmod9$, its trace is zero, and it cannot be zero since $3^4\nmid N$. This leaves one invariant line among four. These fractions motivate the opposite choices in the two cases. No independence assumption is required for the correctness of a certificate.

The program gives each challenge a relative priority from the Hasse semicircle weight, small-prime weights for this family and a truncated quadratic class-number Euler product. It decreases the threshold as the number of remaining calls shrinks. The priority and cutoffs are heuristics. A small cache holds only the invocation number and two timestamps. The main search has a deadline 1,730 seconds after the start of the sequence, leaving a margin for process and verifier overhead.

## Implementation

Let $\chi$ be a discrete logarithm to a common generator of the roots of unity of order $d=\gcd(12,p-1)$, applied to the $((p-1)/d)$-th power of its argument. This is just a table with at most 12 possible values. Compute it on small primes by exponentiation and extend to small integers by addition. For $w=i/j$ and $j=3q$, the four forms $1\pm w$ and $1\pm3w$ use just $j\pm i,q\pm i,j,q$. Thus all character conditions except the final Jacobi symbol can be sieved by table lookup, without modular multiplication for each fraction.

Use simultaneous inversion to initialize the surviving points. A differential addition chain performs the odd multiplication by 45045 or 135135. The remaining 61 or 62 doublings use the Montgomery formulas

$$
 s=(X+Z)^2,\quad t=(X-Z)^2,\quad D=s-t,\qquad
 (X':Z')=(st:D(t+A_{24}D)).
$$

Here $(X:Z)$ is a projective **Montgomery** abscissa. The starting value is $(w^3:1)$. A final zero denominator is only a signal to run the separate exact affine check. Exceptions in the differential arithmetic cannot produce a false certificate.

The CPU implementation uses two 52-bit limbs with AVX-512 IFMA when available. The scalar alternative uses two 64-bit limbs and an unsigned 128-bit integer type. The native code is compiled locally from the embedded source with a C++17 compiler, using OpenMP if available. A working temporary directory allowing execution and enough RAM for the character table are required. Hardware, thread count, build permissions, temporary-file persistence and the prime sampler all affect the probability of a hit.

## Scope and related work

The Suyama family, Montgomery arithmetic, torsion tests, character sieves, class-number weights and Hasse certificates are established ideas. The proposed contribution is their particular combination for the fixed-cardinality Epoch protocol, especially the small-ratio parameterization, simultaneous quadratic, cubic and fourth-power filters, and high-throughput exponent test.

* [Barbulescu, Bos, Bouvier, Kleinjung and Montgomery, *Finding ECM-friendly curves through a study of Galois properties*](https://arxiv.org/abs/1202.4285), especially sections 3.1 and 3.5, describes the Suyama relation and extra divisibility in related families.
* [Sutherland, *Constructing elliptic curves over finite fields with prescribed torsion*](https://arxiv.org/abs/0811.0296) develops efficient torsion-based generation.
* [Shparlinski and Sutherland, *Finding elliptic curves with a subgroup of prescribed size*](https://arxiv.org/abs/1403.7887) addresses a divisibility problem.
* [Bröker and Stevenhagen, *Constructing elliptic curves in almost polynomial time*](https://arxiv.org/abs/math/0511729) allows the algorithm to choose the field.
* The challenge and scoring are due to [Epoch AI, FrontierMath Open Problems](https://epoch.ai/frontiermath/open-problems/elliptic-curve-point-count).

A search of Epoch's listing, GitHub repository descriptions and READMEs, arXiv, and OpenAlex did not reveal an earlier verified submission for this specific target. Public searches cannot establish priority or rule out private solutions.
