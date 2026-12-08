# Week 07 – Task 3 Evidence (CPU4)

Runner: Nguyen Xuan Hai  
QEMU: 10.2.2  
CPU configuration: CPUS=4, QEMU -smp 4

## 1. Main CPU4 test suite

Run:  
`run-20261208-100934-n4fkkxvg/`

Original source SHA:  
`6a3f9e7251378903461fc368c5e945529f7915b0`

Tests: B04, D01, D02, D03, D04, D07, D08 and additional checks.

See:  
[Original test summary](run-20261208-100934-n4fkkxvg/summary.md)

## 2. R08 – Read-ahead trace and counters

Run:  
`r08-20261208-104009-4mqqc90b/`

Source SHA recorded by the original run:  
`2d38df02f5672187a4965ec3b52b92b7b15a0ab5`

Build inputs SHA-256:  
`5415e799252c9ae750b855b153e66dd2435690feaed6ce7f40b6fa7794b03013`

Common configuration:  
`CPUS=4 TRACE=1 SELFTEST=0`

- C0: PASS – zero read-ahead triggers and counters.
- C1: PASS – 31 triggers, 54 data events, 70 read-ahead lookups.
- D04, D07, D08: PASS in both configurations.

See:  
[R08 summary](r08-20261208-104009-4mqqc90b/summary.md)

## 3. Screenshots

- [CPU4 main test summary](screenshots/cpu4-main-summary.png)
- [R08 C0 PASS](screenshots/r08-c0-pass.png)
- [R08 C1 PASS](screenshots/r08-c1-pass.png)

## 4. B0 CPU4 evidence from Quang

- [B0 D03 stress – run 01](../quang/stress/59f4752ab023-B0-STRESS-cpus4-run01.log)
- [B0 stress evidence directory](../quang/stress/)
