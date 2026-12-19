# Thống kê tra cứu và đọc đĩa

[Thiết kế V5](README.md) · Nguyễn Thành Trung · [Mã nguồn đã đo](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/tree/b70e46eacad3eb36f786e135daf056d8bf0f0c92)

## Nguồn truy cập

[cache_stats.h](../../kernel/cache_stats.h) định nghĩa hai nguồn `DEMAND` và `READ_AHEAD`. Trong [bio.c](../../kernel/bio.c), `bread` yêu cầu block cần dùng, `bread_ra` yêu cầu block phục vụ đọc trước. Nguồn được truyền theo lời gọi. Một block do đọc trước nạp vào vẫn được tính là demand hit khi chương trình yêu cầu nó sau đó.

## Chín bộ đếm 64 bit

| Sự kiện | Theo yêu cầu | Đọc trước |
|---|---|---|
| Tra cứu có kết quả | `demand_lookups` | `read_ahead_lookups` |
| Tìm thấy ánh xạ | `demand_lookup_hits` | `read_ahead_lookup_hits` |
| Công bố ánh xạ mới | `demand_lookup_misses` | `read_ahead_lookup_misses` |
| Bỏ qua do cache đầy | — | `read_ahead_skips` |
| Gửi yêu cầu đọc đĩa | `demand_disk_reads` | `read_ahead_disk_reads` |

Mỗi bucket có một phần tử `bucket_stats` được bảo vệ bởi khóa bucket tương ứng. Khi tra cứu lần đầu trượt nhưng lần kiểm tra lại tìm thấy block, `record_lookup_hit` cộng một hit. Các vòng thử chọn lại slot không làm tăng số lượt tra cứu.

Kiểm tra hai đẳng thức trên từng snapshot.

```text
demand_lookups = demand_lookup_hits + demand_lookup_misses
read_ahead_lookups = read_ahead_lookup_hits + read_ahead_lookup_misses + read_ahead_skips
```

## Vì sao số yêu cầu đọc đĩa khác số miss?

- `mapped` cho biết đã có ánh xạ. Nếu `valid` còn bằng 0 khi lấy được khóa ngủ, bên đang giữ khóa có thể phải thực hiện I/O dù tra cứu đã hit.
- `count_read` ghi nhận yêu cầu trước khi gọi trình điều khiển. [Đọc theo cặp](read-ahead.md) có thể nạp hai block bằng một yêu cầu VirtIO. Một cặp có thể tạo hai miss và một lần đọc đĩa.
- `bmap_lookup_ra` có thể cần đọc block chỉ mục gián tiếp. Lượt tra cứu metadata này cũng thuộc nguồn đọc trước.
- K09 kiểm tra trường hợp không còn chỗ. Yêu cầu đọc trước đó cộng một lookup và một skip, không cộng miss hay đọc đĩa.

## Xem và đặt lại thống kê

[API phía người dùng](../../user/user.h) cung cấp `int cachestat(struct cache_stats *)` và `int cachereset(void)`. Khai báo kiểu dữ liệu nằm trong `kernel/cache_stats.h`.

1. [sys_cachestat](../../kernel/sysproc.c) kiểm tra vùng nhớ đầu ra. `bcache_stats_snapshot` khóa các bucket theo thứ tự tăng dần, cộng chín trường và nhả khóa theo thứ tự ngược. Kernel sao chép kết quả sang bộ nhớ người dùng sau khi nhả khóa. Địa chỉ không hợp lệ có thể làm lời gọi trả về −1.
2. `bcache_stats_reset` khóa toàn bộ bucket và xóa bộ đếm. Dữ liệu, ánh xạ, thứ tự LRU và số tham chiếu vẫn được giữ nguyên.
3. Bộ đếm có phạm vi toàn hệ thống. Một yêu cầu đang xử lý có thể ghi lookup trước reset và ghi I/O sau reset. Khi đo, tránh chạy đồng thời công việc khác và ghi rõ phạm vi lấy mẫu.

## Ví dụ kiểm chứng S02

Trong [log khởi động](../../results/demo/demo-26122.log#L87-L99), đọc trước Y tạo một lookup, một miss và một yêu cầu đọc đĩa. Sau đó đọc Y theo yêu cầu tạo một lookup, một hit và không phát sinh yêu cầu đĩa mới. Đây là phép kiểm tra nguồn bộ đếm. Muốn đánh giá hiệu quả đọc trước trên cả tệp, dùng P02. Số lần thử khóa thất bại P04 được đo bằng [bản vá riêng](../../tests/week06/p04-locks.patch).

[Ma trận 21 mã](../../tests/README.md#ma-trận-21-mã) · [Kết quả demo](../../results/demo/README.md) · [Bản trước khi hợp nhất](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/cache_statistics.md)
