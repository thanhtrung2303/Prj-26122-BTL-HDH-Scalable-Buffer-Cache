
#!/bin/bash

set -u

# Usage: ./scripts/p02_log.sh <RA> <RUN>
# RA=0: C0 (Read-ahead OFF)
# RA=1: C1 (Read-ahead ON)

RA="${1:-}"
RUN="${2:-}"
readonly CPUS=4

if [[ "$RA" != "0" && "$RA" != "1" ]]; then
    echo "Usage: ./scripts/p02_log.sh <0|1> <run_number>"
    exit 1
fi

if ! [[ "$RUN" =~ ^[1-9][0-9]*$ ]]; then
    echo "Error: run_number must be a positive integer"
    exit 1
fi

if [[ "$RA" == "0" ]]; then
    CONFIG="C0"
    READ_AHEAD="OFF"
else
    CONFIG="C1"
    READ_AHEAD="ON"
fi

LOG_DIR="results/p02"
LOG_FILE="$LOG_DIR/${CONFIG}_cpus${CPUS}_run${RUN}.log"

mkdir -p "$LOG_DIR"

if [[ -e "$LOG_FILE" ]]; then
    echo "Error: $LOG_FILE already exists."
    echo "Refusing to overwrite an existing result."
    exit 1
fi

QEMU_OUTPUT=$(mktemp)

echo "======================================"
echo " P02 BENCHMARK"
echo " Configuration : $CONFIG"
echo " Read-ahead    : $READ_AHEAD"
echo " Run           : $RUN"
echo " Log           : $LOG_FILE"
echo "======================================"

{
    echo "P02_CONFIGURATION"
    echo "config: $CONFIG"
    echo "read_ahead: $READ_AHEAD"
    echo "run: $RUN"
    echo "RA: $RA"
    echo "CPUS: $CPUS"
    echo "timestamp: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "git_commit: $(git rev-parse HEAD 2>/dev/null || echo unknown)"
    echo "benchmark_sha256: $(sha256sum user/p02bench.c | awk '{print $1}')"
    echo

    echo "===== BUILD ====="

    make clean || exit 1

    echo "===== QEMU AND BENCHMARK ====="

    {
        sleep 3
        printf 'p02bench setup\n'

        # Wait for setup to finish.
        sleep 2

        printf 'p02bench run\n'

        # Give the 200-pass benchmark enough time.
        sleep 20

        # Exit QEMU.
        printf '\001x'
    } | timeout 60s make qemu CPUS="$CPUS" RA="$RA" 2>&1 | tee "$QEMU_OUTPUT"

    PIPE_STATUS=("${PIPESTATUS[@]}")
    QEMU_STATUS=${PIPE_STATUS[1]}

    echo
    echo "===== END OF RUN ====="
    echo "qemu_status: $QEMU_STATUS"

    if [[ "$QEMU_STATUS" -ne 0 ]]; then
        echo "ERROR: QEMU exited with status $QEMU_STATUS"
        rm -f "$QEMU_OUTPUT"
        exit 1
    fi

    # Validate benchmark output.
    if ! grep -q '^P02_RESULT$' "$QEMU_OUTPUT"; then
        echo "ERROR: P02_RESULT was not found."
        rm -f "$QEMU_OUTPUT"
        exit 1
    fi

    if ! grep -q '^passes: 200$' "$QEMU_OUTPUT"; then
        echo "ERROR: Expected passes: 200."
        rm -f "$QEMU_OUTPUT"
        exit 1
    fi

    if ! grep -q '^bytes_read: 19660800$' "$QEMU_OUTPUT"; then
        echo "ERROR: Unexpected bytes_read."
        rm -f "$QEMU_OUTPUT"
        exit 1
    fi

    echo "benchmark_status: PASS"

    rm -f "$QEMU_OUTPUT"

} 2>&1 | tee "$LOG_FILE"

STATUS=${PIPESTATUS[0]}

echo
if [[ "$STATUS" -eq 0 ]]; then
    echo "Benchmark completed: $LOG_FILE"
else
    echo "Benchmark failed (status=$STATUS). Check $LOG_FILE"
fi

exit "$STATUS"
