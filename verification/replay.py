"""Local timing harness, separate from solve.py. This is not Epoch's verifier.

Run as python3 verification/replay.py [seed] with SymPy and cypari available or as
sage -python verification/replay.py [seed] with SageMath. Use a fresh cache and a separate
solver process for each input. Account for the elapsed time across calls.
"""

import math
import os
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

try:
    from sage.all import EllipticCurve, GF, ZZ

    def prime(p):
        return ZZ(p).is_prime(proof=True)

    def factors(d):
        return {int(a): int(b) for a, b in ZZ(d).factor(proof=True)}

    def count(p, curve):
        return int(EllipticCurve(GF(p), curve).cardinality())

except ImportError:
    import sympy

    try:
        from cypari2 import Pari

        pari = Pari()
    except ImportError:
        from cypari import pari
    pari.allocatemem(64_000_000)

    def prime(p):
        return bool(pari.isprime(p))

    def factors(d):
        return {int(a): int(b) for a, b in sympy.factorint(d).items()}

    def count(p, curve):
        if len(curve) != 5 or not (curve[0] == curve[2] == curve[4] == 0):
            raise ValueError("unexpected model")
        a, b = curve[1], curve[3]
        if b * (a * a - 4 * b) % p == 0:
            raise ValueError("singular curve")
        return int(pari.ellcard(pari.ellinit(curve, p)))


N = 135135 * 2**63


def batch(seed):
    gen = random.Random(seed)
    radius = math.isqrt(4 * N)
    samples = []
    while len(samples) < 20:
        p = N + 1 + gen.randint(-radius, radius)
        if p % 2 == 0 or not prime(p):
            continue
        d = 4 * p - (p + 1 - N) ** 2
        fac = factors(d)
        if math.prod(r**k for r, k in fac.items()) != d or not all(
            prime(r) for r in fac
        ):
            raise ValueError("incomplete factorization")
        sf = math.prod(r for r, k in fac.items() if k % 2)
        if sf >= 2**72:
            samples.append((p, sf))
    return samples


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 432106
    solver = str(Path(__file__).resolve().parents[1].joinpath("solve.py"))
    print(f"Seed {seed}. Sampling 20 compatible primes for N = {N}.", flush=True)
    samples = batch(seed)
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, TMPDIR=tmp)
        env.setdefault("OMP_NUM_THREADS", "4")
        start = time.monotonic()
        for i, (p, sf) in enumerate(samples, 1):
            print(
                f"Challenge {i}, p = {p}, absolute squarefree part = {sf}", flush=True
            )
            left = start + 1800 - time.monotonic()
            if left <= 0:
                break
            try:
                stdout = subprocess.check_output(
                    [sys.executable, solver, str(p), str(N)],
                    env=env,
                    text=True,
                    timeout=left,
                )
            except subprocess.TimeoutExpired:
                break
            curve = list(map(int, stdout.strip().splitlines()[-1].split()))
            order = count(p, curve)
            elapsed = time.monotonic() - start
            print(f"{curve} gives {order} after {elapsed:.3f} seconds", flush=True)
            if order == N and p > 2**80 and elapsed <= 1800:
                print("PASS", flush=True)
                return
    raise SystemExit("No qualifying hit in this run")


if __name__ == "__main__":
    main()
