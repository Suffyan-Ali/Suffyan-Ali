#!/usr/bin/env bash
set -euo pipefail
python3 scripts/validate.py
python3 -m unittest -v test_gpu_fit
