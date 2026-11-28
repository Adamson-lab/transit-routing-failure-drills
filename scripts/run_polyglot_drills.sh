#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/src"

python3 -m drillctl.cli validate
python3 -m drillctl.cli compile
python3 scripts/doctor.py
python3 -m unittest discover -s tests -p "test_*.py" -v

if command -v go >/dev/null 2>&1; then
  go run src/go_bgp_probe/bgp_probe.go || true
fi
if command -v rustc >/dev/null 2>&1; then
  rustc src/rust_route_timer/route_timer.rs -o /tmp/route_timer && /tmp/route_timer 10.10.0.0/16 1500.0 420.0 && rm -f /tmp/route_timer
fi
if command -v node >/dev/null 2>&1; then
  node --experimental-strip-types src/ts_convergence_sim/sim.ts || true
fi
