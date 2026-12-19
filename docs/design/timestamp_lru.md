# Timestamp LRU và vòng đời buffer

[Thiết kế V5](README.md) · Nguyễn Thành Trung · [Mã nguồn đã đo](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/tree/b70e46eacad3eb36f786e135daf056d8bf0f0c92)

## Mốc thời gian biểu thị điều gì?

Trong [bio.c](../../kernel/bio.c), `lru_clock` là đồng hồ logic dùng chung. Mỗi lần một buffer mất tham chiếu cuối cùng, `drop_reference` tăng đồng hồ và lưu mốc mới. Giá trị nhỏ hơn biểu thị buffer đã rỗi lâu hơn. Đồng hồ độc lập với tick của QEMU và thời gian chạy benchmark.

| Trường | Ý nghĩa |
|---|---|
| `refcnt` | Số tham chiếu, bao gồm bên đang chờ khóa ngủ và tham chiếu do pin |
| `lastuse` | Mốc lần nhả cuối, được kiểm tra lại dưới khóa bucket |
| `idle_since[i]` | Gợi ý nguyên tử cho vị trí i. Giá trị 0 biểu thị bận, `UNUSED_SLOT` biểu thị chưa dùng, các mốc hợp lệ biểu thị rỗi |
| `reserved[i]` | Có CPU đang giữ chỗ để thay ánh xạ tại vị trí i |

## Quy tắc cập nhật

| Thao tác | Chuyển trạng thái | Tác động |
|---|---|---|
| `binit` | Chưa có ánh xạ | Đặt `lastuse=0`, `idle_since=UNUSED_SLOT` |
| Cấp ánh xạ mới | 0 → 1 | Đặt `lastuse=0`, xóa dấu rỗi |
| Hit trên buffer rỗi | 0 → 1 | Xóa dấu rỗi trước khi tăng tham chiếu |
| `bpin` trên buffer đã có tham chiếu | n → n+1 | Giữ ánh xạ cho [nhật ký](../../kernel/log.c) |
| `brelse` hoặc `bunpin` | 2 → 1 | Buffer vẫn bận, chưa cấp mốc mới |
| `brelse` hoặc `bunpin` | 1 → 0 | Cấp mốc mới, ghi `lastuse` và công bố `idle_since` |

`brelse` nhả khóa ngủ trước khi giảm tham chiếu. `bunpin` chỉ bỏ tham chiếu do pin. Cả hai đường đều giữ khóa bucket khi gọi `drop_reference`. Lúc số tham chiếu về 0, kernel lấy thêm `lru_clock_lock`. Kernel phát hiện giảm dưới 0 và dừng trước khi đồng hồ chạm giá trị dành riêng `UNUSED_SLOT`.

## Chọn nạn nhân trên toàn cache

`oldest_slot` quét tối đa 30 vị trí, bỏ qua slot bận hoặc đã giữ chỗ. Slot chưa dùng được ưu tiên. Trong các slot rỗi đã ánh xạ, chọn mốc nhỏ nhất. Nếu bằng nhau, giữ chỉ số thấp hơn. Kết quả quét chỉ là ứng viên cho [bước xác minh dưới khóa](hash-bucket.md).

Ví dụ khi mọi slot khác đều bận, A có mốc 100, B có mốc 30 và C đang được pin. B được chọn dù nằm ở bucket có chỉ số lớn hơn. Nếu CPU khác sử dụng rồi nhả B trước khi chuyển ánh xạ, timestamp đã thay đổi. CPU đang thay thế phải thử lại kể cả khi B đã rỗi trở lại.

## Khi phép quét không tìm được slot

Kernel khóa tất cả bucket rồi tra lại block đích. Nếu block vừa xuất hiện, kernel trả về hit. Nếu `choose_victim` tìm thấy buffer rỗi, kernel nhả khóa và thử quét lại. Khi thật sự hết buffer, đọc trước tăng bộ đếm skip rồi trả về 0. Đường đọc bắt buộc giữ hành vi `panic("bget: no buffers")` của xv6.

## Kiểm chứng

K05 kiểm tra thứ tự giữa các bucket. K06 kiểm tra lần nhả cuối sau khi pin. K07 kiểm tra tham chiếu của tiến trình đang chờ. K09 ép tình huống cache bị ghim toàn bộ. Lệnh `lru` hiển thị kết quả lúc boot rồi so sánh ứng viên hiện tại với phép quét đầy đủ. Xem [1 CPU](../../results/demo/demo-26122.log#L115-L124) và [4 CPU](../../results/demo/demo-26122.log#L280-L289).

[Ma trận 21 mã](../../tests/README.md#ma-trận-21-mã) · [Kết quả demo](../../results/demo/README.md) · [Bản trước khi hợp nhất](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/timestamp_lru.md)
