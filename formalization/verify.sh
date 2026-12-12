#!/bin/sh
set -eu
cd "$(dirname "$0")"
lean --version
lake build
lake env leanchecker PointCount
lake env leanchecker Lucas
lake env lean Audit.lean
