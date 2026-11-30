# Tuần 6 · Quang · P01 và P04

80/80 mẫu PASS. Mỗi mẫu PASS đã đọc và so sánh 4,194,304 byte.

B0 `59f4752ab02310127774058d8243e05697a10105`  
C0 `bde8afc85922f103066e27c830fb75f0643d63cc`, tắt read-ahead.

## Nhận xét từ 5 lượt mỗi cấu hình

Bộ số liệu gồm 40 lần boot QEMU 10.0.13 trong môi trường Linux của phiên kiểm thử, mỗi lần có một mẫu cold và một mẫu warm. Cả hai bản đều kiểm đúng 4 MiB trong mỗi mẫu.

- **P01 ở 3 CPU.** Trung vị tốc độ đọc của C0 cao hơn B0 khoảng 43,8% ở lần đầu và 18,7% ở lần đọc lại. Các mẫu cold của B0 dao động từ 1,29 đến 2,02 MiB/s, của C0 từ 1,33 đến 2,13 MiB/s. Kết quả phản ánh bốn tiến trình và bộ tệp 64 KiB đã đo.
- **P04 ở 3 CPU.** Trung vị tổng số lần thử khóa thất bại tăng từ 88.635 lên 694.808 ở lần đầu và từ 82.762 lên 1.422.054 ở lần đọc lại. Trên C0, nhóm bucket có nhiều lần thử thất bại nhất, tiếp đến là eviction. Ở lần đầu, khóa LRU clock cũng được lấy 7.285 lần và ghi nhận 2.880 lần thử thất bại theo trung vị. C0 đạt throughput cao hơn trong P01 đồng thời có nhiều lần thử khóa thất bại hơn trong P04.
- **P04 ở 1 CPU.** Cả 20 mẫu đều ghi nhận 0 lần thử khóa thất bại. C0 vẫn có nhiều lần lấy khóa hơn B0, phù hợp với việc mỗi lần đi vào đường miss phải lấy eviction rồi lần lượt lấy 13 khóa bucket.

Có thể đối chiếu trực tiếp lần boot đầu tiên của P04 ở 3 CPU trong [log B0](59f4752ab023-B0-P04-cpus3-r01.log) và [log C0](bde8afc85922-C0-P04-cpus3-r01.log).

## P01 · Đọc đồng thời

Trung vị theo cấu hình và trạng thái cache. MiB/s tính từ 4 MiB đã kiểm tra trong từng mẫu.

| CPU | Cache | B0 PASS | B0 (s) | B0 (MiB/s) | C0 PASS | C0 (s) | C0 (MiB/s) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | cold | 5/5 | 2.4858 | 1.61 | 5/5 | 2.2177 | 1.80 |
| 1 | warm | 5/5 | 1.8627 | 2.15 | 5/5 | 1.6914 | 2.36 |
| 3 | cold | 5/5 | 2.7197 | 1.47 | 5/5 | 1.8919 | 2.11 |
| 3 | warm | 5/5 | 2.3373 | 1.71 | 5/5 | 1.9683 | 2.03 |

## P04 · Số lần lấy khóa và thử lại

Mỗi ô đếm ghi **acquire / TAS thất bại**. Dấu — chỉ loại khóa vắng mặt trong mã nguồn. Tổng được tính trong từng mẫu rồi mới lấy trung vị. Chênh thời gian = 100 × (trung vị thời gian P04 / trung vị P01 − 1) cho cùng cấu hình.

| CPU | Cache | Bản | PASS | Global | Bucket | Eviction | LRU clock | Tổng | Chênh thời gian |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | cold | B0 | 5/5 | 14,592 / 0 | — | — | — | 14,592 / 0 | +12.1% |
| 1 | cold | C0 | 5/5 | — | 76,598 / 0 | 4,429 / 0 | 7,253 / 0 | 88,278 / 0 | +30.1% |
| 1 | warm | B0 | 5/5 | 14,592 / 0 | — | — | — | 14,592 / 0 | +16.9% |
| 1 | warm | C0 | 5/5 | — | 59,826 / 0 | 3,231 / 0 | 7,255 / 0 | 70,338 / 0 | +28.2% |
| 3 | cold | B0 | 5/5 | 14,592 / 88,635 | — | — | — | 14,592 / 88,635 | -21.8% |
| 3 | cold | C0 | 5/5 | — | 77,158 / 484,259 | 4,469 / 164,280 | 7,285 / 2,880 | 88,915 / 694,808 | +21.9% |
| 3 | warm | B0 | 5/5 | 14,592 / 82,762 | — | — | — | 14,592 / 82,762 | -11.2% |
| 3 | warm | C0 | 5/5 | — | 77,186 / 982,539 | 4,471 / 411,699 | 7,282 / 17,671 | 88,934 / 1,422,054 | +33.2% |

## Cách đọc kết quả

Cold là lần đầu sau khi boot ảnh chung. Warm lặp ngay sau cold cùng máy ảo. Bốn tệp có tổng 64 block, cache chứa 30 buffer, nên warm vẫn có thể miss. Hai lần chạy dùng bốn tiến trình đọc đồng thời và cùng thứ tự đọc trong từng tệp.

P04 đếm trên toàn hệ thống trong cửa sổ đo. C0 có khóa thời gian LRU dùng chung. Khi tra cứu ban đầu bị miss, C0 lấy eviction rồi lấy cả 13 khóa bucket để kiểm tra lại. Chênh thời gian giữa hai bản dựng gồm chi phí instrumentation và dao động lịch chạy của host/QEMU.

Tất cả mẫu, kể cả lỗi, ở [samples.csv](samples.csv). Mỗi dòng có đường dẫn đến log UART. SHA ảnh đĩa, bản dựng, môi trường và lệnh ở [environment.json](environment.json).
