# Week 6 Retest — Hai — target integration SHA

## Retest target and provenance

- Requested integration baseline SHA: `bde8afc85922f103066e27c830fb75f0643d63cc`.
- This retest is a test-only descendant of the requested baseline; do not describe the executable run as the unmodified baseline.
- The baseline contains `user/d03test.c` and `user/_cache_stat`, but not D04/D07/D08.
- To make the requested test coverage runnable without changing kernel behavior, this branch adds `user/d04test.c`, `user/d07test.c`, `user/d08test.c` and their Makefile entries.
- Executable source SHA for both C0 and C1 in the latest successful CI run: `b887e0c33ed8b0140ce266b5f2d460a10fb007e5`.
- C0 and C1 use the same executable source SHA, CPU count, and workload. The only configuration difference is `READ_AHEAD_ENABLED`.

## Fixed test configuration

- `CPUS=3`
- `READ_AHEAD_BLOCKS=2`
- `BCACHE_SELFTEST=0`
- `BCACHE_K01=0`
- QEMU: `10.2.1 (Debian 1:10.2.1+ds-1ubuntu3.4)`
- C0: `READ_AHEAD_ENABLED=0`
- C1: `READ_AHEAD_ENABLED=1`

## CI validation

- Latest workflow run: [GitHub Actions run 48020271031](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/actions/runs/48020271031).
- Overall result: `completed / success`.
- Linux job: PASS — formatting check, kernel/filesystem build, `usertests`, B04/D01/D02/D03/D04/D07/D08 in C0 and C1, R08 C0/C1, and crash test.
- macOS job: PASS — toolchain installation and kernel/filesystem build.

## Test coverage and results

- B04, D01, D02: PASS in C0 and C1.
- D03: PASS — shared file, separate files, 3 children, 20 rounds.
- D04: PASS — 16 sequential blocks, data integrity, and EOF.
- D07: PASS — sizes 0, 1023, 1024, and 1025 bytes; EOF verified.
- D08: PASS — direct blocks, first indirect block, 16 blocks across the indirect boundary, EOF, and file size.
- All listed data tests passed in both C0 and C1.
- The R08 logs rerun D04/D07/D08 after `cache_stat reset` so the reported counters belong to the R08 workload.

## R08 counters

Counters captured after `cache_stat reset` in the same successful CI run:

| Counter | C0 (read-ahead OFF) | C1 (read-ahead ON) |
|---|---:|---:|
| Demand lookups | 3113 | 3113 |
| Demand lookup hits | 3054 | 3054 |
| Demand lookup misses | 59 | 59 |
| Demand disk reads | 59 | 59 |
| Read-ahead lookups | 0 | 70 |
| Read-ahead lookup hits | 0 | 70 |
| Read-ahead lookup misses | 0 | 0 |
| Read-ahead skips | 0 | 0 |
| Read-ahead disk reads | 0 | 0 |
| Total lookups | 3113 | 3183 |
| Total disk reads | 59 | 59 |
| Demand hit ratio | 98% | 98% |
| Read-ahead hit ratio | N/A | 100% |

Interpretation: with read-ahead enabled, the trace records read-ahead triggers and data-block requests. The counter summary reports 70 read-ahead lookups, all hits, with no read-ahead disk reads. Total disk reads remained 59 in both configurations for this workload.

## Evidence artifacts

The raw logs are retained as downloadable artifacts of CI run 48020271031:

- `b04-d01-d02-d03-d04-d07-d08-c0-c1-logs` — contains `retest-c0.log` and `retest-c1.log`.
- `r08-c0-c1-trace-and-counters` — contains `r08-c0.log` and `r08-c1.log`.
- Both artifacts record executable source SHA `b887e0c33ed8b0140ce266b5f2d460a10fb007e5`, QEMU version, configuration, and PASS output.
- The R08 C1 log includes `READ_AHEAD_TRIGGER` and `READ_AHEAD_DATA` trace records.
- Screenshots from fresh interactive terminal runs have not yet been added. CI raw logs are available, but they are not a substitute for requested screenshots.

## Acceptance checks

- [x] B04/D01/D02/D03/D04/D07/D08 pass in C0.
- [x] B04/D01/D02/D03/D04/D07/D08 pass in C1.
- [x] C0/C1 logs show the same executable source SHA and CPU count; only `READ_AHEAD_ENABLED` differs.
- [x] R08 counters captured after reset for both configurations.
- [x] R08 trace captured with read-ahead enabled.
- [x] Linux CI job passed.
- [x] macOS CI build passed.
- [ ] Screenshots captured from fresh interactive terminal runs.
