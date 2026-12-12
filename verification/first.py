"""Standalone proof for the sample. Run with Python 3.8+ and no packages."""

from math import gcd, prod

P = 1246400380199855369364361
N = 1246400380200370128814080
CURVE = (0, 254365658808815726825825, 0, 137433509973285836744176, 0)
POINT = (758373767428966020354726, 452228262787791016364807)
ORDER = 576460752303423488
FACTORS = {2: 6, 3: 2, 5: 1, 1639105635321334481659: 1}
CERTS = {
    3: (2, {2: 1}),
    5: (2, {2: 2}),
    11: (2, {2: 1, 5: 1}),
    67: (2, {2: 1, 3: 1, 11: 1}),
    23: (5, {2: 1, 11: 1}),
    7: (3, {2: 1, 3: 1}),
    13: (2, {2: 2, 3: 1}),
    3823: (3, {2: 1, 3: 1, 7: 2, 13: 1}),
    175859: (2, {2: 1, 23: 1, 3823: 1}),
    29: (2, {2: 2, 7: 1}),
    59: (2, {2: 1, 29: 1}),
    157: (5, {2: 2, 3: 1, 13: 1}),
    518729: (3, {2: 3, 7: 1, 59: 1, 157: 1}),
    4149833: (3, {2: 3, 518729: 1}),
    8299667: (2, {2: 1, 4149833: 1}),
    109: (6, {2: 2, 3: 3}),
    37: (2, {2: 2, 3: 2}),
    223: (3, {2: 1, 3: 1, 37: 1}),
    2677: (2, {2: 2, 3: 1, 223: 1}),
    106212653: (3, {2: 2, 7: 1, 13: 1, 109: 1, 2677: 1}),
    1246400380199855369364361: (
        7,
        {2: 3, 3: 1, 5: 1, 67: 1, 175859: 1, 8299667: 1, 106212653: 1},
    ),
    1801: (11, {2: 3, 3: 2, 5: 2}),
    21613: (2, {2: 2, 3: 1, 1801: 1}),
    79: (3, {2: 1, 3: 1, 13: 1}),
    163: (2, {2: 1, 3: 4}),
    15649: (11, {2: 5, 3: 1, 163: 1}),
    3271173067: (2, {2: 1, 3: 3, 7: 2, 79: 1, 15649: 1}),
    314032614433: (5, {2: 5, 3: 1, 3271173067: 1}),
    78508153608251: (2, {2: 1, 5: 3, 314032614433: 1}),
    1639105635321334481659: (7, {2: 1, 3: 1, 7: 1, 23: 1, 21613: 1, 78508153608251: 1}),
}


def check(condition):
    if not condition:
        raise ValueError("invalid certificate")


def product(factors):
    check(all(r >= 2 and e >= 1 for r, e in factors.items()))
    return prod(r**e for r, e in factors.items())


def primes():
    # Complete factorization of q-1 and a primitive element prove primality.
    # Modulo any prime divisor l of q the indicated element has order q-1,
    # forcing l >= q. All factors in q-1 have already been proved prime.
    proved = {2}
    for q, (g, factors) in sorted(CERTS.items()):
        check(q > 2 and product(factors) == q - 1)
        check(set(factors) <= proved and pow(g, q - 1, q) == 1)
        for r in factors:
            check(gcd(pow(g, (q - 1) // r, q) - 1, q) == 1)
        proved.add(q)
    return proved


def main():
    proved = primes()
    check(P in proved and P > 2**80 and N == 135135 * 2**63)
    disc = (P + 1 - N) ** 2 - 4 * P
    check(disc < 0 and -disc == product(FACTORS) and set(FACTORS) <= proved)
    sf = prod(r for r, e in FACTORS.items() if e % 2)
    check(sf > 2**72)

    # The model is y^2=x^3+a*x^2+b*x. Its discriminant is 16*b^2*(a^2-4b).
    c, a, d, b, e = CURVE
    check(c == d == e == 0 and (16 * b * b * (a * a - 4 * b)) % P != 0)
    x, y = POINT
    check(0 <= x < P and 0 <= y < P)
    check((y * y - x * (x * x + a * x + b)) % P == 0)

    # Repeated affine doubling. The first point with y=0 has order two.
    order = 2
    while y:
        check(order < ORDER)
        m = (3 * x * x + 2 * a * x + b) * pow(2 * y, -1, P) % P
        xx = (m * m - a - 2 * x) % P
        y = (m * (x - xx) - y) % P
        x = xx
        order *= 2
    check(x * (x * x + a * x + b) % P == 0 and order == ORDER)
    # Lagrange and Hasse force the only multiple of order in the interval.
    check(N % order == 0 and order * order > 16 * P)
    print(f"Proved p = {P} prime and p > 2^80")
    print(f"Absolute squarefree part of D = {sf} ({sf.bit_length()} bits)")
    print(f"Curve coefficients {CURVE}")
    print(f"Witness point {POINT} has exact order {order}")
    print(f"Proved #E(F_p) = {N}")


if __name__ == "__main__":
    main()
