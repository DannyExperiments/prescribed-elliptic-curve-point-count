"""Match the Sage replays to the original challenge and output sequences."""

import re
from hashlib import sha256
from pathlib import Path

import first
import second

ROOT = Path(__file__).resolve().parents[1]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sequence(text, development=False):
    if development:
        samples = re.findall(r"^sample (\d+) (\d+) (\d+) ", text, re.MULTILINE)
        curves = re.findall(r"^curve (\[[0-9, ]+\]) time ", text, re.MULTILINE)
        counts = re.findall(r"^PARI (\d+) elapsed ([.0-9]+)$", text, re.MULTILINE)
    else:
        samples = re.findall(
            r"^Challenge (\d+), p = (\d+), absolute squarefree part = (\d+)$",
            text,
            re.MULTILINE,
        )
        curves = re.findall(r"^(\[[0-9, ]+\]) gives ", text, re.MULTILINE)
        counts = re.findall(
            r" gives (\d+) after ([.0-9]+) seconds$", text, re.MULTILINE
        )
    require(len(samples) == len(curves) == len(counts) > 0, "incomplete run")
    elapsed = [float(t) for _, t in counts]
    require(
        elapsed == sorted(elapsed) and 0 < elapsed[0] <= elapsed[-1] <= 1800,
        "clock outside budget",
    )
    return list(zip(samples, curves, [int(n) for n, _ in counts]))


def check(name, data, seed, hit, digest):
    path = ROOT / "receipts"
    original = (path / (name + "-run.txt")).read_text()
    sage = (path / ("sage-" + name + ".txt")).read_text()
    require(f"{digest}  solve.py" in sage, "solver hash")
    require(
        f"Seed {seed}. Sampling 20 compatible primes for N = {data.N}." in sage,
        "sampling label",
    )
    require(sage.rstrip().endswith("PASS"), "missing Sage success")
    baseline = sequence(original, development=(name == "first"))
    repeated = sequence(sage)
    require(len(repeated) == hit <= 20, "unexpected hit index")
    require(repeated == baseline, "different samples, coefficients or orders")
    for index, ((label, p, sf), curve, order) in enumerate(repeated, 1):
        require(int(label) == index, "challenge sequence")
        require(int(p) > 2**80 and int(sf) >= 2**72, "sampling thresholds")
        require((order == data.N) == (index == hit), "wrong first hit")
    require(int(p) == data.P and curve == str(list(data.CURVE)), "wrong final curve")
    require(
        re.findall(r"^Checking i=\d+ j=\d+$", sage, re.MULTILINE)
        == re.findall(r"^Checking i=\d+ j=\d+$", original, re.MULTILINE),
        "search fractions",
    )
    print(f"{name}: {hit} inputs, outputs and point counts match the Sage replay.")


if __name__ == "__main__":
    solver_hash = sha256((ROOT / "solve.py").read_bytes()).hexdigest()
    check("first", first, 432106, 5, solver_hash)
    check("second", second, int(solver_hash[:16], 16), 15, solver_hash)
