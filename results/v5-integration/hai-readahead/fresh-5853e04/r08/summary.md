# R08 – Read-ahead trace and counters, CPU4

- Source HEAD: `5853e04b9b081c5f76a3651cf1b391af27a903bf`
- Build inputs SHA-256: `a62c38279fcc79c74e44c07914ac9c6db87383bd39660003a691653700102963`
- Working tree: `clean`
- Common flags: `CPUS=4 TRACE=1 SELFTEST=0`

| Config | Result | Details | Raw log |
|---|---|---|---|
| C0 | PASS | 0 triggers; 0 data events; 0 read-ahead lookups; 0 read-ahead disk reads | [r08-c0.log](r08-c0.log) |
| C1 | PASS | 14 triggers; 28 data events; 36 read-ahead lookups; 0 read-ahead disk reads | [r08-c1.log](r08-c1.log) |
