#!/bin/bash
# Job Slurm do Ex01 (classificação binária sobre o MNIST).
#
# Submissão (no nó controller):
#   sbatch ex01_mnist.sbatch [argumentos do Ex01_ClassificationNetwork.py]
# Exemplo:
#   sbatch ex01_mnist.sbatch --model mlp --dataset odd-or-even --epochs 2
#
# Sem sistema de arquivos compartilhado, /opt/tcc precisa existir no nó de
# compute (código + .venv) antes da submissão: --chdir e --output são
# resolvidos lá, não no controller.

#SBATCH --job-name=ex01-mnist
#SBATCH --partition=lab
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=1500M
#SBATCH --time=00:30:00
#SBATCH --chdir=/opt/tcc/src
#SBATCH --output=/opt/tcc/logs/%x-%j.out

set -euo pipefail

echo "job ${SLURM_JOB_ID} em $(hostname), ${SLURM_CPUS_PER_TASK} CPU(s)"

# Limita o TF às CPUs alocadas pelo Slurm (por padrão ele usaria todas as
# do host físico).
export TF_NUM_INTRAOP_THREADS="${SLURM_CPUS_PER_TASK}"
export TF_NUM_INTEROP_THREADS=1

/opt/tcc/.venv/bin/python Ex01_ClassificationNetwork.py --out-dir "/opt/tcc/results/${SLURM_JOB_ID}" "$@"
