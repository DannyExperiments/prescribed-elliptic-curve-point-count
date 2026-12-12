"""Cross-check the logs, search parameters, certificates and manuscript."""

from hashlib import sha256
from pathlib import Path
import re
import sys
import first
import second

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import solve  # noqa: E402


def check(test):
    if not test:
        raise ValueError("inconsistent research records")


def recover(data, name, terminal, index, tested):
    p, n = data.P, data.N
    log = (ROOT / "receipts" / (name + "-run.txt")).read_text()
    source = (ROOT / "paper" / "manuscript.tex").read_text()
    match = re.search(r"Checking i=(\d+) j=(\d+)", log)
    check(match is not None)
    i, j = map(int, match.groups())
    w = i * pow(j, -1, p) % p
    check(0 < i < j // 3 and j % 3 == 0)
    check(all((j // 3) % d for d in range(2, 1 + int((j // 3) ** 0.5))))
    check(p % 12 == 1 and p % 9 != 1)
    for x, power in [
        (w, 2),
        ((1 - w) * (1 + 3 * w), 2),
        ((1 + w) * (1 - 3 * w), 2),
        ((1 - w * w) ** 3 * (1 - 9 * w * w), 4),
        (1 - 9 * w * w, 3),
        (w * (1 - w * w), 3),
        (4 * w * w + 5, 2),
    ]:
        check(pow(x, (p - 1) // power, p) == 1)
    check(solve.certificate(w, p, n) == (data.CURVE, data.ORDER))
    # Recover the witness from the testing point with a second,
    # right-to-left multiplication. The sign of the y coordinate may vary.
    _, a, _, b, _ = data.CURVE
    x = pow(w, 4, p)
    y = solve.sqrt_mod(x * (x * x + a * x + b), p)

    def add(r, s):
        if r is None:
            return s
        if s is None:
            return r
        x, y = r
        h, k = s
        if x == h and (y + k) % p == 0:
            return None
        if x == h:
            m = (3 * x * x + 2 * a * x + b) * pow(2 * y, -1, p) % p
        else:
            m = (y - k) * pow(x - h, -1, p) % p
        u = (m * m - a - x - h) % p
        return u, (m * (x - u) - y) % p

    r, s = None, (x, y)
    h = 135135
    while h:
        if h % 2:
            r = add(r, s)
        h //= 2
        s = add(s, s)
    check(r[0] == data.POINT[0] and (r[1] ** 2 - data.POINT[1] ** 2) % p == 0)
    for _ in range(data.ORDER.bit_length() - 2):
        r = add(r, r)
    check(r == (terminal, 0) and add(r, r) is None)
    check(f"Challenge {index}, priority" in log)
    check(f"{tested} tests in " in log)
    check(f"Certified #E = {n}, witness of exact order {data.ORDER}" in log)
    check(str(p) in log and str(list(data.CURVE)) in log)
    for value in [p, n, a, b, i, j, *data.POINT, terminal, p + 1 - n, tested]:
        check(str(value) in source.replace(r"\,", ""))
    print(
        f"Matched field {name}, search fraction {i}/{j}, point, table and terminal doubling."
    )


def main():
    digest = sha256((ROOT / "solve.py").read_bytes()).hexdigest()
    check(digest == "e747467098982c41fe55b3e32b1012c1368973569995af3993a7c23b54a75ef0")
    check(int(digest[:16], 16) == 16665366395518200897)
    recover(first, "first", 369459090163994897659194, 5, 1038397440)
    recover(second, "second", 1051947659764732884433737, 15, 2903284736)


if __name__ == "__main__":
    main()
