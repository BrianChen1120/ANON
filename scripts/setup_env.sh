#!/usr/bin/env bash
# Create the conda environment "anon" with the exact package versions of the paper.
#     bash scripts/setup_env.sh
set -euo pipefail
cd "$(dirname "$0")/.."
conda create -y -n anon python=3.12
conda run -n anon pip install -r requirements.txt
conda run -n anon python -c "import torch, swift; print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), '| ms-swift', swift.__version__)"
