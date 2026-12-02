#!/usr/bin/env bash
#SBATCH --job-name=riscv-voi
#SBATCH --partition=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=02:00:00
#SBATCH --output=all-tests-%j.out

set -euo pipefail

# Submit from the repository root; Slurm writes the log in that directory.
cd "${SLURM_SUBMIT_DIR:?Submit this job with sbatch from the repository root}"
campaign="likelihood-campaign"
if [[ ! -f VOI_Belief.py || ! -f "$campaign/likelihoods.npz" ]]; then
    echo "Expected VOI_Belief.py and $campaign/likelihoods.npz in $PWD" >&2
    exit 1
fi

if [[ ! -f .venv/bin/activate ]]; then
    echo "Expected project virtual environment at $PWD/.venv" >&2
    exit 1
fi
# shellcheck source=/dev/null
source .venv/bin/activate
python_bin="$VIRTUAL_ENV/bin/python"

export PYTHONUNBUFFERED=1
if ! "$python_bin" -c 'import numpy'; then
    echo "NumPy is unavailable in $VIRTUAL_ENV; install it in the project virtual environment" >&2
    exit 1
fi

echo "Job ${SLURM_JOB_ID:-unknown} on ${HOSTNAME:-unknown}, campaign $campaign"
echo "Starting $(date -u '+%Y-%m-%d %H:%M:%S UTC')"

exec "$python_bin" -u VOI_Belief.py "$campaign" --depth 2 --seed 8 --all
