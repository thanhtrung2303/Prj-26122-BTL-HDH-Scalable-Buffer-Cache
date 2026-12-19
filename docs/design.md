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

## Tra cứu, giữ chỗ và thay thế

1. [bio.c](../kernel/bio.c) ánh xạ cặp thiết bị và block bằng `(blockno + dev) % 97`. Khi tìm thấy buffer, kernel tăng số tham chiếu trong khi giữ khóa bucket.
2. Khi trượt cache, `oldest_slot` quét `idle_since`, ưu tiên slot chưa dùng rồi đến buffer rỗi lâu nhất. Kernel giữ chỗ bằng `reserved` dưới khóa của slot và nhả khóa này trước khi lấy khóa bucket.
3. Kernel khóa bucket nguồn và đích theo chỉ số tăng dần, chỉ khóa một lần nếu trùng bucket. Kernel tra lại khóa đích, kiểm tra số tham chiếu và timestamp trước khi chuyển buffer. Nếu một CPU khác vừa cài cùng block, kernel dùng lại buffer đó.
4. Khi số tham chiếu giảm về 0, kernel cập nhật `lastuse` và `idle_since` theo đồng hồ logic. Nếu phép quét không tìm được slot, kernel khóa toàn bộ bucket để xác nhận cache đã hết chỗ. Yêu cầu đọc trước có thể bỏ qua khi toàn bộ buffer đang bận.

## Timestamp LRU và pin

`brelse` nhả khóa ngủ rồi giảm số tham chiếu. `bunpin` bỏ một tham chiếu do pin. Chỉ lần giảm về 0 mới tăng đồng hồ logic dưới `lru_clock_lock` và công bố mốc rỗi. Ví dụ, một buffer chuyển từ 2 xuống 1 vẫn được bảo vệ. Lần chuyển từ 1 về 0 mới làm mới timestamp.

`oldest_slot` bỏ qua slot bận hoặc đang được giữ chỗ. Nếu hai mốc bằng nhau, thứ tự quét ưu tiên chỉ số thấp hơn. CPU khác vẫn có thể lấy tham chiếu sau khi quét. Khi kiểm tra dưới khóa phát hiện kết quả đã thay đổi, kernel thử lại. Nếu xác nhận toàn bộ cache đang bận, đường đọc trước trả về rỗng và đếm một lần bỏ qua. Đường đọc bắt buộc giữ cách xử lý `panic("bget: no buffers")` của xv6.

## Đọc trước tuần tự

[Đường đọc tệp](../kernel/file.c) lưu lịch sử riêng trên mỗi tệp đang mở. [fs.c](../kernel/fs.c) so sánh offset kế tiếp và số block. Hai lần đọc liên tiếp trong cùng một block chưa đủ để kích hoạt. Khi chương trình đọc sang block liền kề thứ hai, kernel có thể nạp trước hai block tiếp theo, giới hạn bởi EOF. Một bước nhảy offset làm chuỗi bắt đầu lại.

Kernel tra ánh xạ mà không cấp phát block mới. Nếu hai block vật lý liền nhau và có thể lấy cả hai buffer an toàn, `prefetch_pair` gửi [một yêu cầu VirtIO](../kernel/virtio_disk.c). Nếu buffer thứ hai đang bị khóa, kernel tránh chờ khóa ngủ thứ hai khi còn giữ buffer đầu. Với địa chỉ rời nhau, kernel đọc từng block. Đọc trước chạy đồng bộ nên lợi ích phụ thuộc vào kiểu truy cập.

## Thống kê cache

[Chín bộ đếm](../kernel/cache_stats.h) chia theo nguồn truy cập. Hit là tìm thấy ánh xạ. Nếu nội dung chưa hợp lệ, một hit vẫn có thể cần I/O.

| Nhóm | Theo yêu cầu | Đọc trước |
|---|---|---|
| Tra cứu | `demand_lookups` | `read_ahead_lookups` |
| Trúng | `demand_lookup_hits` | `read_ahead_lookup_hits` |
| Trượt | `demand_lookup_misses` | `read_ahead_lookup_misses` |
| Bỏ qua khi hết chỗ | — | `read_ahead_skips` |
| Yêu cầu đọc đĩa | `demand_disk_reads` | `read_ahead_disk_reads` |

[Hai syscall](../kernel/sysproc.c) cung cấp `cachestat` để lấy tổng các bucket và `cachereset` để xóa bộ đếm. Đặt lại thống kê vẫn giữ nội dung cache. Một lần đọc theo cặp có thể nạp hai block nên số yêu cầu I/O giảm không đồng nghĩa lượng byte giảm cùng tỷ lệ.

## Kiểm chứng và giới hạn

[Ma trận kiểm thử](../tests/README.md#ma-trận-21-mã) đối chiếu K01/K03 với ánh xạ, K05–K07 với LRU, K09 với cache đầy, R08 với cửa sổ đọc trước và S02 với nguồn bộ đếm. [Runner demo](../demo/run.py) áp dụng bản vá trong thư mục tạm. P04 đo số lần thử lấy khóa thất bại bằng bản dựng riêng.

V5 vẫn quét mảng khi chọn nạn nhân và dùng chung đồng hồ LRU. [Số liệu B0/V4/V5](../results/20261219-main-b70e46e/perf/summary.md) cho thấy mức cải thiện thay đổi theo pha cache và số CPU. Xem [yêu cầu mở rộng](requirements.md#giới-hạn) và [bản thiết kế trước khi gộp](references.md).
