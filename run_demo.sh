#!/usr/bin/env bash
# One-shot demo: downloads Qwen3.5-4B (pinned revision) and the ANON adapter from Hugging Face,
# runs ANON on examples/, writes the predictions plus a canvas/mask per photo for any outpainter,
# and checks the outputs against examples/expected.jsonl (greedy decoding, so they should match).
#     bash scripts/setup_env.sh      # once
#     bash run_demo.sh
set -euo pipefail
cd "$(dirname "$0")"
PY="conda run --no-capture-output -n anon python"
$PY -m anon.infer --images examples --out outputs/demo.jsonl --canvas-dir outputs/canvas
$PY scripts/check_expected.py outputs/demo.jsonl examples/expected.jsonl
