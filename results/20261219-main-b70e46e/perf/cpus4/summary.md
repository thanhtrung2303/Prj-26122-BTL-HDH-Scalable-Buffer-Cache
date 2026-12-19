# xv6-riscv · 4 CPU · 10 lần mỗi điểm

| Chỉ số | Pha | Bản | TB ± độ lệch chuẩn mẫu | Trung vị |
|---|---|---|---:|---:|
| P01 mib_s | cold | B0 | 4.188 ± 0.139 | 4.136 |
| P01 mib_s | cold | V4 | 8.650 ± 0.239 | 8.707 |
| P01 mib_s | cold | V5 | 8.761 ± 0.182 | 8.756 |
| P01 mib_s | warm | B0 | 4.430 ± 0.302 | 4.363 |
| P01 mib_s | warm | V4 | 9.110 ± 0.718 | 8.775 |
| P01 mib_s | warm | V5 | 8.822 ± 0.226 | 8.810 |
| P04 total_failed | cold | B0 | 9932.100 ± 1047.716 | 9797.000 |
| P04 total_failed | cold | V4 | 39566.500 ± 5432.349 | 38779.000 |
| P04 total_failed | cold | V5 | 1520.100 ± 867.929 | 1342.000 |
| P04 total_failed | warm | B0 | 9419.600 ± 1455.502 | 9494.500 |
| P04 total_failed | warm | V4 | 41269.700 ± 5986.590 | 41431.500 |
| P04 total_failed | warm | V5 | 1247.600 ± 715.867 | 1008.500 |
| P04 total_acquires | cold | B0 | 14592.000 ± 0.000 | 14592.000 |
| P04 total_acquires | cold | V4 | 39793.700 ± 65.498 | 39788.000 |
| P04 total_acquires | cold | V5 | 39844.900 ± 14.067 | 39844.500 |
| P04 total_acquires | warm | B0 | 14592.000 ± 0.000 | 14592.000 |
| P04 total_acquires | warm | V4 | 38793.700 ± 1803.141 | 39802.000 |
| P04 total_acquires | warm | V5 | 39329.000 ± 1367.942 | 39841.500 |
| P04 bucket_failed | cold | B0 | 0.000 ± 0.000 | 0.000 |
| P04 bucket_failed | cold | V4 | 13674.200 ± 2182.967 | 13770.500 |
| P04 bucket_failed | cold | V5 | 796.500 ± 924.728 | 394.500 |
| P04 bucket_failed | warm | B0 | 0.000 ± 0.000 | 0.000 |
| P04 bucket_failed | warm | V4 | 12422.800 ± 3837.122 | 12158.500 |
| P04 bucket_failed | warm | V5 | 667.600 ± 679.564 | 466.000 |
| P04 eviction_failed | cold | B0 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | cold | V4 | 25268.500 ± 4256.669 | 24199.500 |
| P04 eviction_failed | cold | V5 | 78.000 ± 39.967 | 69.500 |
| P04 eviction_failed | warm | B0 | 0.000 ± 0.000 | 0.000 |
| P04 eviction_failed | warm | V4 | 28212.200 ± 2949.898 | 27572.000 |
| P04 eviction_failed | warm | V5 | 79.600 ± 74.189 | 59.000 |
| P04 lru_clock_failed | cold | B0 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | cold | V4 | 623.800 ± 181.979 | 594.000 |
| P04 lru_clock_failed | cold | V5 | 645.600 ± 229.967 | 647.500 |
| P04 lru_clock_failed | warm | B0 | 0.000 ± 0.000 | 0.000 |
| P04 lru_clock_failed | warm | V4 | 634.700 ± 188.011 | 665.000 |
| P04 lru_clock_failed | warm | V5 | 500.400 ± 159.490 | 514.500 |
| P02 elapsed_ticks | seq | V4-C0 | 32.000 ± 1.700 | 31.500 |
| P02 elapsed_ticks | seq | V4-C1 | 24.400 ± 2.011 | 24.000 |
| P02 elapsed_ticks | seq | V5-C0 | 33.100 ± 1.370 | 33.000 |
| P02 elapsed_ticks | seq | V5-C1 | 24.900 ± 1.287 | 25.000 |
| P02 read_ahead_lookups | seq | V4-C0 | 0.000 ± 0.000 | 0.000 |
| P02 read_ahead_lookups | seq | V4-C1 | 35600.000 ± 0.000 | 35600.000 |
| P02 read_ahead_lookups | seq | V5-C0 | 0.000 ± 0.000 | 0.000 |
| P02 read_ahead_lookups | seq | V5-C1 | 35600.000 ± 0.000 | 35600.000 |
| P02 total_disk_reads | seq | V4-C0 | 19598.000 ± 0.000 | 19598.000 |
| P02 total_disk_reads | seq | V4-C1 | 10198.000 ± 0.000 | 10198.000 |
| P02 total_disk_reads | seq | V5-C0 | 19598.000 ± 0.000 | 19598.000 |
| P02 total_disk_reads | seq | V5-C1 | 10198.000 ± 0.000 | 10198.000 |

## 4 CPU

| Chỉ số | So sánh | Trước | Sau | Thay đổi | Nhận xét |
|---|---|---:|---:|---:|---|
| P01 cold | B0 → V5 | 4.188 | 8.761 | +109.21% | Tốt hơn |
| P01 cold | V4 → V5 | 8.650 | 8.761 | +1.28% | Tốt hơn |
| P04 cold | B0 → V5 | 9932.100 | 1520.100 | -84.70% | Tốt hơn |
| P04 cold | V4 → V5 | 39566.500 | 1520.100 | -96.16% | Tốt hơn |
| P01 warm | B0 → V5 | 4.430 | 8.822 | +99.14% | Tốt hơn |
| P01 warm | V4 → V5 | 9.110 | 8.822 | -3.16% | Kém hơn |
| P04 warm | B0 → V5 | 9419.600 | 1247.600 | -86.76% | Tốt hơn |
| P04 warm | V4 → V5 | 41269.700 | 1247.600 | -96.98% | Tốt hơn |
| P02 seq | V4-C0 → V4-C1 | 31.500 | 24.000 | -23.81% | Tốt hơn |
| P02 seq | V5-C0 → V5-C1 | 33.000 | 25.000 | -24.24% | Tốt hơn |
| P02 seq | V4-C1 → V5-C1 | 24.000 | 25.000 | +4.17% | Kém hơn |
