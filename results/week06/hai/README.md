# Week 6 Retest — Hai — target integration SHA

## Retest target and provenance

- Requested integration baseline SHA: `bde8afc85922f103066e27c830fb75f0643d63cc`.
- This branch was created directly from that exact commit.
- The baseline contains `user/d03test.c` and `user/_cache_stat`, but not D04/D07/D08.
- To make the requested test coverage runnable without changing kernel behavior, this branch adds only `user/d04test.c`, `user/d07test.c`, `user/d08test.c` and their Makefile entries.
- Executable retest SHA for both C0 and C1: `c9b5cedb494a6358d64ea477908fd4d97fb0fcf4`.
- The raw logs were committed in `0cf752a`; that commit changes only the two evidence log files. No kernel source or read-ahead implementation was changed by the test harness or evidence commits.
- Do not describe the run as being on the unmodified baseline SHA. It is a test-only descendant of the requested baseline.

## Fixed test configuration

- `CPUS=3`
- `READ_AHEAD_BLOCKS=2`
- `BCACHE_SELFTEST=0`
- `BCACHE_K01=0`
- QEMU: `10.2.2 (qemu-10.2.2-1.fc44)`
- C0: `READ_AHEAD_ENABLED=0`
- C1: `READ_AHEAD_ENABLED=1`
- Both configurations were run at the same executable source SHA with the same workload and CPU count; only `READ_AHEAD_ENABLED` differed.

## Test coverage and results

- D03: PASS — shared file, separate files, and all 20 rounds.
- D04: PASS — 16 sequential blocks, data integrity, and EOF.
- D07: PASS — sizes 0, 1023, 1024, and 1025 bytes; EOF verified.
- D08: PASS — direct blocks, first indirect block, 16 blocks across the indirect boundary, EOF, and file size.
- All four tests passed in both C0 and C1. The logs include the second D04/D07/D08 run after cache-counter reset for R08.

## R08 counters

| Counter | C0 (read-ahead OFF) | C1 (read-ahead ON) |
|---|---:|---:|
| Demand lookups | 3089 | 3089 |
| Demand lookup hits | 3032 | 3032 |
| Demand lookup misses | 57 | 57 |
| Demand disk reads | 57 | 57 |
| Read-ahead lookups | 0 | 70 |
| Read-ahead lookup hits | 0 | 70 |
| Read-ahead lookup misses | 0 | 0 |
| Read-ahead skips | 0 | 0 |
| Read-ahead disk reads | 0 | 0 |
| Total lookups | 3089 | 3159 |
| Total disk reads | 57 | 57 |
| Demand hit ratio | 98% | 98% |
| Read-ahead hit ratio | N/A | 100% |

Interpretation: with read-ahead enabled, the run recorded 70 read-ahead lookups, all hits, with no read-ahead disk reads. Total disk reads remained 57 in both configurations for this workload.

## Evidence files

- `r08-c0.log` — complete captured C0 terminal session.
- `r08-c1.log` — complete captured C1 terminal session.
- Both logs record executable source SHA `c9b5cedb494a6358d64ea477908fd4d97fb0fcf4`, QEMU version, configuration, PASS output, and R08 counters.
- Fresh screenshots have not yet been added; the raw terminal logs are the current evidence.

## Acceptance checks

- [x] C0 D03/D04/D07/D08 PASS.
- [x] C1 D03/D04/D07/D08 PASS.
- [x] C0/C1 logs show the same executable source SHA and configuration except `READ_AHEAD_ENABLED`.
- [x] R08 counters captured after reset for both configurations.
- [x] Raw C0/C1 logs committed.
- [ ] Screenshots captured from the fresh runs.
- [x] `git diff --cached --check` passed after normalizing line endings and trailing whitespace.
