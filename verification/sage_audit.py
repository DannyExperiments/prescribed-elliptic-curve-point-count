"""Sage cross-check of the two stated curves, without importing any search code."""

from sage.all import EllipticCurve, GF, ZZ
from sage.env import SAGE_VERSION
import first
import second


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(c, i, j):
    p = ZZ(c.P)
    require(p.is_prime(proof=True) and p > 2**80, "field")
    n = ZZ(135135) * 2**63
    require(n == c.N, "target")
    d = (p + 1 - n) ** 2 - 4 * p
    require(d < 0 and abs(d).squarefree_part() >= 2**72, "discriminant")
    K = GF(p)
    E = EllipticCurve(K, c.CURVE)
    require(E.discriminant() != 0, "singular")
    w = K(i) / K(j)
    a = (1 - w) ** 3 * (3 * w + 1) / (4 * w * w) - 2 * w
    require(E.a_invariants() == (0, a, 0, w * w, 0), "construction")
    W = E(w * w, w * (w * w - 1) / 2)
    require(3 * W == E(0) and W != E(0), "point of order 3")
    Q = E(*c.POINT)
    P = E.lift_x(w**4)
    require(135135 * P in (Q, -Q), "witness")
    m = ZZ(c.ORDER)
    require(m.is_power_of(2) and m * Q == E(0) and (m // 2) * Q != E(0), "order")
    require(m * m > 16 * p and n % m == 0, "Hasse")
    # Inspect rational points above each abscissa in the two division polynomials.
    for k in (3, 4):
        roots = E.division_polynomial(k).roots(multiplicities=False)
        pts = [R for x in roots for R in E.lift_x(x, all=True)]
        pts = list(set(pts + [E(0)]))
        require(len(pts) == k * k and all(k * R == E(0) for R in pts), "torsion")
    # Use a fresh model for the group-size computation to avoid any cached order.
    F = EllipticCurve(K, c.CURVE).short_weierstrass_model()
    size = F.cardinality()
    require(size == n, "cardinality")
    print(f"p = {p}, squarefree part = {abs(d).squarefree_part()}")
    print(f"Full rational 3- and 4-torsion. Witness order = {m}. #E = {size}.")


if __name__ == "__main__":
    print("SageMath", SAGE_VERSION)
    inspect(first, 2229249, 28008291)
    inspect(second, 337186, 70644669)
    print("PASS")
