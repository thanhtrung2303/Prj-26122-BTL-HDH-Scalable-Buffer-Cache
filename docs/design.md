# Thiết kế buffer cache trên xv6-riscv

## Từ xv6 gốc đến V5

Bản nền B0 dùng một khóa chung để quản lý danh sách buffer. Khi nhiều tiến trình truy cập các block khác nhau, chúng vẫn phải lần lượt lấy khóa đó để tra cứu. V5 chia bảng ánh xạ thành nhiều bucket, giữ chính sách thay thế trên toàn cache bằng timestamp và bổ sung đọc trước cho tệp tuần tự.

| Thành phần | B0 | V5 |
|---|---|---|
| Tra cứu | Duyệt danh sách dưới khóa chung | Băm theo thiết bị và số block, khóa riêng trên từng bucket |
| Thay thế | Chọn buffer rỗi theo thứ tự danh sách | Quét dấu thời gian, giữ chỗ rồi xác minh dưới khóa |
| Đọc tuần tự | Đọc theo yêu cầu | Có thể đọc trước tối đa hai block |
| Quan sát | Đối chứng của P01/P04 | Chín bộ đếm cache và bộ đo tranh chấp riêng |

## Bất biến và đồng bộ

- Mỗi cặp `(dev, blockno)` có tối đa một buffer đang ánh xạ. Trường `mapped` biểu thị ánh xạ, còn `valid` cho biết dữ liệu đã sẵn sàng.
- `refcnt` bảo vệ buffer đã được giữ, bao gồm bên đang chờ khóa ngủ và các tham chiếu do `bpin` tạo. Chỉ buffer có `refcnt == 0` mới đủ điều kiện thay thế.
- Khóa bucket bảo vệ ánh xạ và tham chiếu. Khóa ngủ của buffer bảo vệ nội dung. Kernel nhả khóa quay của cache trước khi chờ khóa ngủ hoặc thực hiện I/O.
- Khi cần hai bucket, kernel lấy khóa theo chỉ số tăng dần. Tất cả đường chuyển ánh xạ dùng cùng thứ tự này để tránh vòng chờ.

Bản đo `b70e46e` dùng **30 buffer, 97 bucket và cửa sổ đọc trước tối đa 2 block**. Xem [cấu hình kernel](../kernel/param.h) và [kết quả sau tích hợp](../results/20261219-main-b70e46e/README.md).

## Tài liệu chuyên sâu

[Mục lục thiết kế](design/README.md) liên kết từng chủ đề với người phụ trách, mã nguồn và ca kiểm thử.

| Chủ đề | Nội dung |
|---|---|
| [Tích hợp](design/integration.md) | Sơ đồ luồng đọc, giao diện và thứ tự lấy khóa |
| [Hash bucket](design/hash-bucket.md) | Cạnh tranh giữa hai CPU, giữ chỗ theo slot và kiểm tra lại ánh xạ |
| [Timestamp LRU](design/timestamp_lru.md) | Mốc lần nhả cuối, pin/unpin và xử lý cache đầy |
| [Thống kê](design/cache_statistics.md) | Chín bộ đếm, snapshot, reset và cách phân biệt hit với I/O |
| [Đọc trước](design/read-ahead.md) | Lịch sử theo tệp, giới hạn EOF và ghép yêu cầu VirtIO |

## Kiểm chứng và giới hạn

V5 vẫn quét mảng khi chọn nạn nhân và dùng chung đồng hồ LRU. [So sánh B0/V4/V5](../results/20261219-main-b70e46e/perf/summary.md) cho thấy mức cải thiện thay đổi theo pha cache và số CPU. Xem [ma trận 21 mã](../tests/README.md#ma-trận-21-mã), [hướng dẫn demo](../demo/README.md) và [phạm vi mở rộng](requirements.md#giới-hạn).
