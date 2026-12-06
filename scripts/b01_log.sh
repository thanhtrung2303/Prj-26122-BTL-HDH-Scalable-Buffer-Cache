#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 || ! $1 =~ ^C[01]$ ]]; then
    echo "Usage: bash scripts/b01_log.sh <C0|C1>" >&2
    exit 1
fi

CONFIG=$1
RA=${CONFIG#C}
CPUS=4
COMMAND="make clean && make qemu CPUS=$CPUS RA=$RA"

cd "$(git rev-parse --show-toplevel)"
SHA=$(git rev-parse HEAD)
SHORT_SHA=$(git rev-parse --short "$SHA")
TREE_STATUS=$(git status --short)

LOG_DIR="results/week07/cpus4/trung"
mkdir -p "$LOG_DIR"
LOG_FILE=$(mktemp "$LOG_DIR/${SHORT_SHA}_${CONFIG}_B01_cpus${CPUS}_XXXXXX.log")
trap 'printf "\nLog: %s\n" "$LOG_FILE"' EXIT

{
    printf 'SHA: %s\nWorking tree:\n%s\n' "$SHA" "${TREE_STATUS:-clean}"
    printf 'CPUS=%s\nRA=%s\n' "$CPUS" "$RA"
    qemu-system-riscv64 --version || echo "QEMU version unavailable"
    printf 'Command: %s\n\n' "$COMMAND"
} > "$LOG_FILE" 2>&1

script --quiet --append --return --command "$COMMAND" "$LOG_FILE"
