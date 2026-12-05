# Lượt tập demo của Quang

Ngày 05/12/2026, chạy một lượt cho mỗi tổ hợp P01/P04, B0/C0 và 1/3 CPU bằng chế độ `live`. Tám lần boot QEMU tạo 16 mẫu cold/warm. Cả 16 mẫu đều kiểm đúng 4 MiB. Mốc kernel vẫn là B0 `59f4752` và C0 `bde8afc`. Chi tiết bản dựng, máy chạy và lệnh thực tế ở [environment.json](environment.json).

| P01 ở 3 CPU | B0 (MiB/s) | C0 (MiB/s) |
|---|---:|---:|
| Lần đầu sau boot | 3,31 | 3,17 |
| Lần đọc lại | 3,25 | 3,03 |

Ở buổi tập này, P01 cho tốc độ C0 thấp hơn B0 ở cả hai pha trên 3 CPU. Năm lượt của tuần 6 cho trung vị theo chiều ngược lại. Một lượt minh họa cách đo và đọc log. Thời gian bao gồm kiểm dữ liệu và lịch chạy của host/QEMU. Chưa có phép đo tách riêng nguyên nhân biến động giữa hai buổi.

P04 ở 3 CPU ghi nhận 28.907 lần thử khóa thất bại trên B0 và 338.712 lần trên C0 ở pha cold. Ở pha warm, B0 có 16.250 lần và C0 có 645.113 lần. Có thể đối chiếu [CSV của buổi tập](samples.csv), [log P04 B0](59f4752ab023-B0-P04-cpus3-r01.log) và [log P04 C0](bde8afc85922-C0-P04-cpus3-r01.log). Kết luận tuần 6 dùng [bộ 80 mẫu riêng](../../integration/week06-quang/summary.md).

Xem lại chính lượt tập này từ thư mục gốc repo.

```bash
python3 scripts/quang_demo.py replay --results results/week07/quang-demo
```
