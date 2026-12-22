#!/bin/bash
# Start only on localhost; no access from your network or the internet.
set -euo pipefail
BASE="${FLAGSHIP_HOME:-$HOME/Flagship-Projects}"
mkdir -p "$BASE/.portfolio-logs"
pids=()
stop(){ for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done; }
trap stop EXIT
trap 'exit 130' INT TERM
for port in 8500 8501 8502 8503; do
  if lsof -nP -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
    echo "Port $port is busy. Stop the old dashboard (Control+C) and retry."; exit 1
  fi
done
repos=(ecommerce-business-intelligence customer-churn-retention-intelligence retail-demand-forecasting)
for i in 0 1 2; do
  dir="$BASE/${repos[$i]}"
  [ -x "$dir/.venv/bin/python" ] || { echo "Run setup.sh first."; exit 1; }
  (cd "$dir" && exec .venv/bin/python -m streamlit run app.py --server.address 127.0.0.1 --server.port "$((8501+i))" --server.headless true) >"$BASE/.portfolio-logs/${repos[$i]}.log" 2>&1 &
  pids+=("$!")
done
(cd "$BASE/ecommerce-business-intelligence/portfolio" && exec python3 -m http.server 8500 --bind 127.0.0.1) >"$BASE/.portfolio-logs/hub.log" 2>&1 &
pids+=("$!")
for port in 8500 8501 8502 8503; do
  ok=0
  for i in $(seq 1 90); do
    if curl -fsS --max-time 2 "http://127.0.0.1:$port/" >/dev/null 2>&1; then ok=1; break; fi
    sleep 1
  done
  [ "$ok" = 1 ] || { echo "Service on port $port failed. Check $BASE/.portfolio-logs."; exit 1; }
done
echo "Portfolio ready: http://localhost:8500"
echo "Keep this Terminal open; Control+C stops all four services."
open "http://localhost:8500"
wait
