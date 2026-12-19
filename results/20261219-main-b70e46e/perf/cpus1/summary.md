# xv6-riscv · 1 CPU · 10 lần mỗi điểm

| Chỉ số | Pha | Bản | TB ± độ lệch chuẩn mẫu | Trung vị |
|---|---|---|---:|---:|
| P01 mib_s | cold | B0 | 3.906 ± 0.162 | 3.935 |
| P01 mib_s | cold | V4 | 8.122 ± 0.536 | 8.128 |
| P01 mib_s | cold | V5 | 7.758 ± 0.387 | 7.809 |
| P01 mib_s | warm | B0 | 4.778 ± 0.391 | 4.849 |
| P01 mib_s | warm | V4 | 10.132 ± 1.383 | 10.442 |
| P01 mib_s | warm | V5 | 9.824 ± 1.279 | 10.074 |
| P04 total_failed | cold | B0 | 0.000 ± 0.000 | 0.000 |
| P04 total_failed | cold | V4 | 0.000 ± 0.000 | 0.000 |
| P04 total_failed | cold | V5 | 0.000 ± 0.000 | 0.000 |
| P04 total_failed | warm | B0 | 0.000 ± 0.000 | 0.000 |
| P04 total_failed | warm | V4 | 0.000 ± 0.000 | 0.000 |
| P04 total_failed | warm | V5 | 0.000 ± 0.000 | 0.000 |
| P04 total_acquires | cold | B0 | 14592.000 ± 0.000 | 14592.000 |
| P04 total_acquires | cold | V4 | 38445.000 ± 2024.614 | 39218.000 |
| P04 total_acquires | cold | V5 | 39610.100 ± 645.165 | 39831.500 |
| P04 total_acquires | warm | B0 | 14592.000 ± 0.000 | 14592.000 |
| P04 total_acquires | warm | V4 | 35575.500 ± 1895.240 | 35389.000 |
| P04 total_acquires | warm | V5 | 35901.600 ± 3303.060 | 35076.000 |
| P04 bucket_failed | cold | B0 | 0.000 ± 0.000 | 0.000 |
| P04 bucket_failed | cold | V4 | 0.000 ± 0.000 | 0.000 |
| P04 bucket_failed | cold | V5 | 0.000 ± 0.000 | 0.000 |
| P04 bucket_failed | warm | B0 | 0.000 ± 0.000 | 0.000 |
| P04 bucket_failed | warm | V4 | 0.000 ± 0.000 | 0.000 |
| P04 bucket_failed | warm | V5 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | cold | B0 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | cold | V4 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | cold | V5 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | warm | B0 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | warm | V4 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | warm | V5 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | cold | B0 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | cold | V4 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | cold | V5 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | warm | B0 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | warm | V4 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | warm | V5 | 0.000 ± 0.000 | 0.000 |
| P02 elapsed_ticks | seq | V4-C0 | 24.000 ± 0.000 | 24.000 |
| P02 elapsed_ticks | seq | V4-C1 | 19.800 ± 0.919 | 20.000 |
| P02 elapsed_ticks | seq | V5-C0 | 24.300 ± 0.483 | 24.000 |
| P02 elapsed_ticks | seq | V5-C1 | 20.000 ± 0.000 | 20.000 |
| P02 read_ahead_lookups | seq | V4-C0 | 0.000 ± 0.000 | 0.000 |
| P02 read_ahead_lookups | seq | V4-C1 | 35600.000 ± 0.000 | 35600.000 |
| P02 read_ahead_lookups | seq | V5-C0 | 0.000 ± 0.000 | 0.000 |
| P02 read_ahead_lookups | seq | V5-C1 | 35600.000 ± 0.000 | 35600.000 |
| P02 total_disk_reads | seq | V4-C0 | 19598.000 ± 0.000 | 19598.000 |
| P02 total_disk_reads | seq | V4-C1 | 10198.000 ± 0.000 | 10198.000 |
| P02 total_disk_reads | seq | V5-C0 | 19598.000 ± 0.000 | 19598.000 |
| P02 total_disk_reads | seq | V5-C1 | 10198.000 ± 0.000 | 10198.000 |

## 1 CPU

| Chỉ số | So sánh | Trước | Sau | Thay đổi | Nhận xét |
|---|---|---:|---:|---:|---|
| P01 cold | B0 → V5 | 3.906 | 7.758 | +98.58% | Tốt hơn |
| P01 cold | V4 → V5 | 8.122 | 7.758 | -4.48% | Kém hơn |
| P04 cold | B0 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P04 cold | V4 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P01 warm | B0 → V5 | 4.778 | 9.824 | +105.61% | Tốt hơn |
| P01 warm | V4 → V5 | 10.132 | 9.824 | -3.03% | Kém hơn |
| P04 warm | B0 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P04 warm | V4 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P02 seq | V4-C0 → V4-C1 | 24.000 | 20.000 | -16.67% | Tốt hơn |
| P02 seq | V5-C0 → V5-C1 | 24.000 | 20.000 | -16.67% | Tốt hơn |
| P02 seq | V4-C1 → V5-C1 | 20.000 | 20.000 | +0.00% | Bằng nhau |
