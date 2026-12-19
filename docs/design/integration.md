# Tích hợp từ lời gọi đọc tệp đến VirtIO

[Thiết kế V5](README.md) · Nguyễn Thành Trung tổng hợp · [Mã nguồn đã đo](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/tree/b70e46eacad3eb36f786e135daf056d8bf0f0c92)

## Luồng đọc một tệp thường

```mermaid
flowchart TD
    A["fileread giữ khóa inode"] --> B{"Bật đọc trước?"}
    B -->|C0| C["readi"]
    B -->|C1| D["readi_ra"]
    C --> E["bread lấy block theo yêu cầu"]
    D --> E
    E --> F["bget_ref tìm hoặc tạo ánh xạ"]
    F --> G["Lấy khóa ngủ của buffer"]
    G --> H{"Dữ liệu hợp lệ?"}
    H -->|Chưa| I["Đọc đĩa và đặt valid"]
    H -->|Rồi| J["Sao chép dữ liệu và brelse"]
    I --> J
    J --> K{"C1 và đủ điều kiện đọc trước?"}
    K -->|Có| L["Tra ánh xạ và nạp tối đa hai block"]
    K -->|Không| M["Xử lý phần còn lại hoặc trả kết quả"]
    L --> M
```

Sơ đồ mô tả một đoạn đọc thành công. [file.c](../../kernel/file.c) quản lý offset, [fs.c](../../kernel/fs.c) ánh xạ block logic sang block vật lý, [bio.c](../../kernel/bio.c) quản lý cache và [virtio_disk.c](../../kernel/virtio_disk.c) giao tiếp với thiết bị.

## Hợp đồng giao diện

| Hàm | Cam kết khi thành công | Trách nhiệm bên gọi |
|---|---|---|
| `bget_ref` | Giữ một tham chiếu, chưa lấy khóa ngủ | Lấy khóa trước khi truy cập nội dung hoặc trả tham chiếu nếu bỏ cuộc |
| `bread`, `bread_ra` | Trả buffer có dữ liệu hợp lệ và đang giữ khóa ngủ | Kiểm tra kết quả rỗng với đọc trước. Gọi `brelse` khi xong |
| `bwrite` | Ghi buffer khi bên gọi đang giữ khóa ngủ | Tiếp tục chịu trách nhiệm nhả buffer |
| `bpin`, `bunpin` | Tăng hoặc giảm tham chiếu để giữ ánh xạ cho nhật ký | Cân bằng pin với unpin. Xem [log.c](../../kernel/log.c) |
| `prefetch_pair` | Trả số block đã xử lý từ 0 đến 2 và tự nhả buffer | Cập nhật biên cửa sổ theo kết quả |

## Thứ tự lấy khóa

| Tình huống | Quy tắc |
|---|---|
| Hit | Giữ khóa bucket để tăng tham chiếu, nhả trước khi chờ khóa ngủ |
| Đổi ánh xạ | Nhả khóa slot sau khi đặt `reserved`. Khóa bucket theo thứ tự tăng dần, nhả theo thứ tự ngược |
| Nhả tham chiếu cuối | Giữ khóa bucket rồi lấy `lru_clock_lock` để cấp timestamp |
| Snapshot, reset hoặc xác minh hết chỗ | Khóa toàn bộ bucket theo thứ tự tăng dần. Nhả trước khi sao chép sang bộ nhớ người dùng |
| Đọc cặp | Có khóa ngủ thứ nhất thì chỉ thử lấy khóa thứ hai. Nếu không lấy được, trả tham chiếu tạm và xử lý block đầu |

Không giữ spinlock cache trong lúc chờ khóa ngủ hoặc thiết bị. [Thuật toán giữ chỗ](hash-bucket.md) bảo vệ việc đổi ánh xạ. [Timestamp LRU](timestamp_lru.md) bảo vệ thứ tự tái sử dụng. [Bộ đếm](cache_statistics.md) phân biệt tra cứu với I/O trên [đường đọc trước](read-ahead.md).

## Phân biệt các bản dựng

| Lệnh chạy từ thư mục gốc | Phạm vi |
|---|---|
| `make qemu CPUS=4` | Bản thường với cấu hình của [Makefile](../../Makefile) |
| `make test` | Hồi quy trên 4 CPU với RA và SELFTEST bật/tắt |
| `make demo CPUS=1` hoặc `make demo CPUS=4` | [Runner](../../demo/run.py) dùng bản sao tạm với các hook demo. K01 chỉ bật khi có nhiều hart |
| `make demo-check` | Tự động chạy bốn lệnh trên cả hai cấu hình |

Khi đổi cờ biên dịch của bản thường, lưu dữ liệu cần giữ trước khi chạy `make clean` vì lệnh này xóa `fs.img`. Dùng [quy trình đo riêng](../../tests/README.md#đo-hiệu-năng) để tái lập P01/P02/P04. Các số liệu minh họa trong shell và bộ đo 10 mẫu có phạm vi khác nhau.

[Ma trận 21 mã](../../tests/README.md#ma-trận-21-mã) · [Kết quả demo](../../results/demo/README.md) · [Bản trước khi hợp nhất](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/integration.md)
