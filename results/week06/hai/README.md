# Week 6 Retest — Hai — target integration SHA

## Retest target and provenance

- Requested integration baseline SHA: `bde8afc85922f103066e27c830fb75f0643d63cc`.
- This branch was created directly from that exact commit.
- The baseline contains `user/d03test.c` and `user/_cache_stat`, but not D04/D07/D08.
- Current test-branch HEAD after preparing this harness: `221bc05b0e2ecd203f832e6a4dfe912bb3f5e66b` (update this value after any further commit).\n\nThis branch adds only the missing user-space test programs (`user/d04test.c`, `user/d07test.c`, `user/d08test.c`) and their Makefile entries. No kernel source or read-ahead implementation is changed.
- Therefore the actual executable retest source is the tip of this branch, a test-only descendant of the requested baseline. Do not label the run as being on the unmodified baseline SHA.

## Fixed test configuration

- `CPUS=3`
- `READ_AHEAD_BLOCKS=2`
- `BCACHE_SELFTEST=0`
- `BCACHE_K01=0`
- QEMU: record the exact local version in each log.
- C0: `READ_AHEAD_ENABLED=0`
- C1: `READ_AHEAD_ENABLED=1`
- C0/C1 must use the same branch HEAD, workload, CPU count, and all settings except `READ_AHEAD_ENABLED`.

## Test coverage

- D03: shared-file and separate-file concurrent reads.
- D04: 16 sequential blocks, data integrity, EOF.
- D07: file sizes 0, 1023, 1024, 1025 bytes, data integrity, EOF.
- D08: 16 blocks crossing the direct/indirect boundary, data integrity, EOF, file size.
- R08: reset cache counters, run D04/D07/D08, capture counters for each configuration.

## Fresh evidence status

**Status: NOT RUN — fresh QEMU retest still required.**

The following raw logs and screenshots must be produced by running QEMU on the user's Fedora environment. No PASS result is claimed in this folder yet.

Expected files:
- `r08-c0.log`
- `r08-c1.log`
- `README.md` updated with actual run metadata and observed counters.
- Screenshots showing D03/D04/D07/D08 PASS and the R08 C0/C1 counters.

## Run procedure

1. Checkout this branch and record its exact HEAD SHA with `git rev-parse HEAD`.
2. Run C0 with `READ_AHEAD_ENABLED=0`; build and boot with `make CPUS=3 qemu`; execute `d03test`, `d04test`, `d07test`, `d08test`; then run `cache_stat reset`, `d04test`, `d07test`, `d08test`, `cache_stat`. Capture the complete terminal session as `r08-c0.log`.
3. Stop QEMU, change only `READ_AHEAD_ENABLED` to `1`, rebuild and repeat the identical sequence; capture as `r08-c1.log`.
4. Record actual results. Never copy old Week 4 counters into these new logs.

## Acceptance checks

- [ ] C0 D03/D04/D07/D08 PASS.
- [ ] C1 D03/D04/D07/D08 PASS.
- [ ] C0/C1 logs show the same test-branch HEAD and configuration except `READ_AHEAD_ENABLED`.
- [ ] R08 counters captured after reset for both configurations.
- [ ] Screenshots captured from the fresh runs.
- [ ] `git diff --check` passes.
