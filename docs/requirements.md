# Đối chiếu yêu cầu đề tài 26122

Nguyễn Xuân Hải phụ trách phân tích yêu cầu ban đầu. Bảng cập nhật ngày 19/12/2026 dùng mã R01–R06 của nhóm. Mã ca kiểm thử chi tiết nằm trong [ma trận nghiệm thu](../tests/README.md#ma-trận-21-mã).

| Mã | Yêu cầu | Triển khai và cách kiểm tra |
|---|---|---|
| R01 | Khóa riêng cho từng bucket | [97 bucket và giữ chỗ theo slot](../kernel/bio.c). K01 kiểm tra hai hart cùng miss trên 4 CPU. K03 kiểm tra di chuyển buffer. |
| R02 | Timestamp LRU | [K05, K06, K07 và LIVE](../results/demo/README.md) kiểm tra chọn buffer rỗi lâu nhất, lần nhả cuối và tiến trình chờ. |
| R03 | Đọc trước tuần tự | [Phát hiện chuỗi đọc](../kernel/fs.c) và [I/O theo cặp](../kernel/virtio_disk.c). Đối chiếu OFF/ON bằng P02 và lệnh `ra`. |
| R04 | Thống kê hit/miss | [Cấu trúc bộ đếm](../kernel/cache_stats.h), kiểm thử snapshot/reset và S02 trong [log demo](../results/demo/demo-26122.log). |
| R05 | Đo thông lượng, đọc tuần tự và tranh chấp | [P01, P02, P04](../results/20261219-main-b70e46e/README.md) với 10 mẫu mỗi điểm trên 1 và 4 CPU. |
| R06 | Demo cuối kỳ | [Bốn lệnh](../demo/README.md) chạy thành công trên cả hai cấu hình. Đối chiếu B0 bằng số liệu đã lưu trong `perf`. |

## Giới hạn

Hai hạng mục mở rộng là ghi trả dữ liệu bằng tác vụ nền (write-back flusher) và chọn dung lượng cache lúc boot. Nhóm chưa đưa hai hạng mục này vào phạm vi nghiệm thu V5. Cấu hình đã đo dùng 30 buffer. Cơ chế đọc trước chạy đồng bộ.

Xem [thiết kế và quy tắc khóa](design/integration.md), [cách tái lập phép đo](../tests/README.md#đo-hiệu-năng) và [nguồn minh chứng theo thành viên](contributions.md).
