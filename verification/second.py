"""Standalone proof for the sample. Run with Python 3.8+ and no packages."""

from math import gcd, prod

P = 1246400380199720559637093
N = 1246400380200370128814080
CURVE = (0, 700721911132024957041717, 0, 336858892574731895449235, 0)
POINT = (658429586069948214502530, 336422518324522973424929)
ORDER = 1152921504606846976
FACTORS = {2: 4, 3: 2, 300981649: 1, 105295765360871: 1}
CERTS = {
    3: (2, {2: 1}),
    19: (2, {2: 1, 3: 2}),
    229: (6, {2: 2, 3: 1, 19: 1}),
    13: (2, {2: 2, 3: 1}),
    79: (3, {2: 1, 3: 1, 13: 1}),
    5: (2, {2: 2}),
    11: (2, {2: 1, 5: 1}),
    23: (5, {2: 1, 11: 1}),
    277: (5, {2: 2, 3: 1, 23: 1}),
    525193: (5, {2: 3, 3: 1, 79: 1, 277: 1}),
    163: (2, {2: 1, 3: 4}),
    193: (5, {2: 6, 3: 1}),
    7: (3, {2: 1, 3: 1}),
    17: (3, {2: 4}),
    103: (5, {2: 1, 3: 1, 17: 1}),
    181: (2, {2: 2, 3: 2, 5: 1}),
    73: (5, {2: 3, 3: 2}),
    1753: (7, {2: 3, 3: 1, 73: 1}),
    2287682531: (7, {2: 1, 5: 1, 7: 1, 103: 1, 181: 1, 1753: 1}),
    4575365063: (5, {2: 1, 2287682531: 1}),
    863618457101503: (3, {2: 1, 3: 1, 163: 1, 193: 1, 4575365063: 1}),
    1246400380199720559637093: (2, {2: 2, 3: 1, 229: 1, 525193: 1, 863618457101503: 1}),
    14251: (3, {2: 1, 3: 1, 5: 3, 19: 1}),
    570041: (3, {2: 3, 5: 1, 14251: 1}),
    300981649: (7, {2: 4, 3: 1, 11: 1, 570041: 1}),
    47: (5, {2: 1, 23: 1}),
    521: (3, {2: 3, 5: 1, 13: 1}),
    137: (3, {2: 3, 17: 1}),
    823: (3, {2: 1, 3: 1, 137: 1}),
    37: (2, {2: 2, 3: 2}),
    1777: (5, {2: 4, 3: 1, 37: 1}),
    10663: (3, {2: 1, 3: 1, 1777: 1}),
    105295765360871: (7, {2: 1, 5: 1, 7: 2, 47: 1, 521: 1, 823: 1, 10663: 1}),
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
