#!/usr/bin/env bash
# Regenerate every figure and data file. The option --study also reruns the
# 200-configuration delayed-capture study (about 9 minutes).
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}

$PY tests/test_identities.py
$PY scripts/fig_as3_projection.py
$PY scripts/fig_as3_flowfield.py
$PY scripts/fig_guaranteed_loss_geometry.py
$PY scripts/sliding_validation.py
$PY scripts/fig_ias_trajectories.py
$PY scripts/fig_stackelberg_trajectories.py
$PY scripts/payoff_sweep.py
$PY scripts/fig_payoff_comparison.py
$PY scripts/delayed_capture_counterexample.py
$PY scripts/make_readme_media.py
if [[ "${1:-}" == "--study" ]]; then
    $PY scripts/delayed_capture_study.py
fi
