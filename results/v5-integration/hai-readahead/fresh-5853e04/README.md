# Fresh verification — Hai read-ahead

Tested source commit:
5853e04b9b081c5f76a3651cf1b391af27a903bf

Author:
NguyenXuanHai202233383 <xuanhaivk05@gmail.com>

## Results

- Pair CPU1: PASS, 450 requests; all bytes and EOF verified.
- Pair CPU4: PASS, 391 requests; all bytes and EOF verified.
- Stress: B0/C0/C1, CPU1 and CPU4, 10 runs per combination; 60/60 PASS.
- R08 CPU4:
  - C0: PASS, 0 triggers, 0 data events, 0 RA lookups, 0 RA disk reads.
  - C1: PASS, 14 triggers, 28 data events, 36 RA lookups, 0 RA disk reads.
- Week07 CPU4: C0 19/19 PASS; C1 19/19 PASS.

## Commands

python3 scripts/check_pair26122.py --cpus 1
python3 scripts/check_pair26122.py --cpus 4
python3 scripts/quang_cpus4.py --suite stress --sha HEAD
python3 scripts/week7_r08.py
make test

Raw logs and runner outputs are preserved in the subdirectories.
Stress B0 logs are baseline results; C0/C1 are the configurations tested
against the source commit above.
