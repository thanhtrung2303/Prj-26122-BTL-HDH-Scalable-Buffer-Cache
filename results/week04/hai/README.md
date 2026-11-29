# Week 04 – Hai: Read-ahead Testing Evidence

## 1. Scope

This evidence covers:
- D03: concurrent shared-file and separate-file reads.
- D04: sequential read and EOF.
- D07: file-size boundary and EOF behavior.
- D08: direct/indirect block boundary.
- R08: paired read-ahead OFF/ON comparison.

## 2. Test provenance

The complete D03/D04/D07/D08 and R08 test suite was executed on:

| Item | Value |
|---|---|
| Tested source SHA | `4364d308b665ea48ff07146033075302f5bbad4c` |
| Commit | `4364d30 test: complete week 4 read-ahead evidence` |
| CPU count | `CPUS=3` |
| `READ_AHEAD_BLOCKS` | `2` |
| `BCACHE_SELFTEST` | `0` |
| `BCACHE_K01` | `0` |
| QEMU | `10.2.2` |

The requested historical SHA `bde8afc85922f103066e27c830fb75f0643d63cc`
was inspected separately. It contains `user/d03test.c` and `cache_stat`,
but does not contain `user/d04test.c`, `user/d07test.c`, or
`user/d08test.c`. Therefore, the complete test suite cannot be attributed
to that historical SHA. The full test suite was run on `4364d30`, which
contains all four test programs.

## 3. Paired configuration

C0 and C1 were run on the same source SHA with the same settings.
Only `READ_AHEAD_ENABLED` differs.

| Setting | C0 | C1 |
|---|---:|---:|
| `READ_AHEAD_ENABLED` | `0` | `1` |
| `READ_AHEAD_BLOCKS` | `2` | `2` |
| `BCACHE_SELFTEST` | `0` | `0` |
| `BCACHE_K01` | `0` | `0` |
| `CPUS` | `3` | `3` |

Raw terminal captures:
- `r08-c0.log`: C0, read-ahead disabled.
- `r08-c1.log`: C1, read-ahead enabled.

Both logs record the source SHA, configuration, QEMU version, test output,
and cache statistics.

## 4. D03 – Concurrent reads

C0 and C1:
- Shared-file test: PASS.
- Separate-file test: PASS.
- Three children, 20 rounds: PASS.

## 5. D04 – Sequential read

C0 and C1:
- 16 sequential blocks read.
- Data and EOF verified.
- Result: PASS.

## 6. D07 – File size and EOF

C0 and C1:
- File sizes 0, 1023, 1024, and 1025 bytes tested.
- Data and EOF checks: PASS.

## 7. D08 – Direct and indirect blocks

C0 and C1:
- Direct blocks: PASS.
- First indirect block: PASS.
- 16 blocks and indirect boundary: PASS.
- EOF and file size: PASS.

## 8. R08 – Read-ahead comparison

For each configuration, statistics were reset before running:
`d04test`, `d07test`, and `d08test`.

| Metric | C0: OFF | C1: ON |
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

C1 recorded 70 read-ahead lookups, all reported as hits. Both configurations
recorded 57 total disk reads. This workload does not demonstrate reduced
disk I/O or a performance improvement; no performance gain is claimed.

The C1 raw terminal log contains an initial mistyped `cache_stat` command.
The statistics reported in this README are from the subsequent successful
`cache_stat reset` and test sequence.

## 9. Final configuration

The evidence worktree was tested with:
- `READ_AHEAD_ENABLED=0` for C0.
- `READ_AHEAD_ENABLED=1` for C1.
- `READ_AHEAD_BLOCKS=2`.
- `BCACHE_SELFTEST=0`.
- `BCACHE_K01=0`.
- `CPUS=3`.

The original documentation branch configuration is not changed by the
separate test worktree.
