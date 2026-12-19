#!/bin/bash
# Rebuild all workspace analysis metrics, figures, report, and README summary.
set -e
cd "$(dirname "$0")/.."
python3 scripts/cfd_study_postprocess.py
python3 scripts/run_fsi_study.py
python3 scripts/fsi_postprocess.py
python3 scripts/fea_verification.py
python3 scripts/modal_postprocess.py
python3 scripts/analytical_checks.py
python3 scripts/derive_metrics.py
python3 scripts/grid_independence.py
python3 scripts/resolution_checks.py
python3 scripts/build_figures.py
python3 scripts/build_report.py
python3 scripts/update_readme.py
echo "Analysis rebuild complete"
