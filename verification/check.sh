#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
for line in Path('SHA256SUMS.txt').read_text().splitlines():
    expected, filename = line.split('  ', 1)
    if sha256(Path(filename).read_bytes()).hexdigest() != expected:
        raise SystemExit("Failed checksum for " + filename)
print("SHA-256 checks passed.")
PY
python3 -B verification/first.py
python3 -B verification/second.py
python3 -B verification/reconstruct.py
python3 -B verification/negative_controls.py
python3 -B verification/transcripts.py
python3 -B visualization/window.py
