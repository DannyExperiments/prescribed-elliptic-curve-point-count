"""Recompute the 16^3 illustration from the first field and the original search."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from solve import certificate, TARGET  # noqa: E402

P = 1246400380199855369364361
J = 28008291
START = 2227065
SIZE = 4096


def stage(i):
    w = i * pow(J, -1, P) % P

    def residue(value, k):
        return pow(value, (P - 1) // k, P) == 1

    if not (residue((1 - w) * (1 + 3 * w), 2) and residue((1 + w) * (1 - 3 * w), 2)):
        return 0
    if not residue((1 - w * w) ** 3 * (1 - 9 * w * w), 4):
        return 1
    if not residue(1 - 9 * w * w, 3):
        return 2
    if not (residue(w, 2) and residue(w * (1 - w * w), 3)):
        return 3
    if not residue(4 * w * w + 5, 2):
        return 4
    if certificate(w, P, TARGET) is None:
        return 5
    return 6


def window():
    return "".join(str(stage(i)) for i in range(START, START + SIZE))


if __name__ == "__main__":
    data = window()
    hits = [START + n for n, k in enumerate(data) if k == "6"]
    print([sum(int(k) >= s for k in data) for s in range(7)], hits)
    if hits != [2229249]:
        raise ValueError("window does not match the recorded example")
    page = Path(__file__).with_name("index.html")
    if page.exists() and data not in page.read_text():
        raise ValueError("stale figure")
