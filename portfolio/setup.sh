#!/bin/bash
# Prepare all three flagship apps on a Mac. No sudo or system changes.
set -euo pipefail
BASE="${FLAGSHIP_HOME:-$HOME/Flagship-Projects}"
OWNER="Himanshusharma000"
mkdir -p "$BASE"
command -v git >/dev/null || { echo "Install Git / Apple Command Line Tools first."; exit 1; }
command -v python3 >/dev/null || { echo "Install Python 3.11 or 3.12 first."; exit 1; }
python3 -c 'import sys; assert sys.version_info >= (3,11), "Python 3.11+ required"'
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
repos=(ecommerce-business-intelligence customer-churn-retention-intelligence retail-demand-forecasting)
for repo in "${repos[@]}"; do
  dir="$BASE/$repo"
  if [ -d "$dir/.git" ]; then
    cd "$dir"
    git pull --ff-only
  elif [ -e "$dir" ]; then
    echo "Existing non-Git directory: $dir. Will not overwrite."; exit 1
  else
    git clone "https://github.com/$OWNER/$repo.git" "$dir"
    cd "$dir"
  fi
  [ -x .venv/bin/python ] || python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
  case "$repo" in
    ecommerce*)
      if [ ! -s data/processed/retail_clean.csv ] || [ ! -s data/processed/retail.db ]; then
        .venv/bin/python download_data.py; .venv/bin/python pipeline.py
      fi
      .venv/bin/python test_dashboard.py ;;
    customer*)
      if [ ! -s models/best_model.joblib ] || [ ! -s outputs/test_predictions.csv ]; then
        .venv/bin/python download_data.py; .venv/bin/python train.py
      fi ;;
    retail*)
      # Reuse the already-downloaded UCI ZIP from the BI project, if present.
      mkdir -p data/raw
      if [ ! -f data/raw/online_retail_ii.zip ] && [ -f "$BASE/ecommerce-business-intelligence/data/raw/online_retail_ii.zip" ]; then
        cp "$BASE/ecommerce-business-intelligence/data/raw/online_retail_ii.zip" data/raw/
      fi
      if [ ! -s outputs/holdout_predictions.csv ] || [ ! -s outputs/inventory_forecast.csv ]; then
        .venv/bin/python forecast_historical.py
      fi
      .venv/bin/python test_historical.py ;;
  esac
done
echo "All projects prepared. Starting local portfolio..."
exec /bin/bash "$BASE/ecommerce-business-intelligence/portfolio/launch.sh"
