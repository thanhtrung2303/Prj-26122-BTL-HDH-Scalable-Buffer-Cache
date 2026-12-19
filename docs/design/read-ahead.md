# Đọc trước tuần tự và I/O theo cặp

[Thiết kế V5](README.md) · Nguyễn Xuân Hải · [Mã nguồn đã đo](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/tree/b70e46eacad3eb36f786e135daf056d8bf0f0c92)

## Điểm tích hợp

Khi bật `READ_AHEAD_ENABLED`, [fileread](../../kernel/file.c) gọi `readi_ra` cho tệp thường trong lúc giữ khóa inode. [struct file](../../kernel/file.h) lưu lịch sử cùng với offset của lần mở tệp. Hai lần mở độc lập có lịch sử riêng. Các descriptor cùng trỏ đến một `struct file` dùng chung lịch sử và offset.

| Trường | Vai trò |
|---|---|
| `ra_has_history` | Đã có lần đọc hợp lệ để so sánh |
| `ra_next_off` | Vị trí byte mong đợi ở lần tiếp theo |
| `ra_last_block` | Block logic vừa đọc |
| `ra_seq_blocks` | Số block tuần tự, bão hòa tại ngưỡng cấu hình |
| `ra_prefetch_end` | Biên phải không bao gồm của vùng đã đọc trước |

## Phát hiện và mở rộng cửa sổ

[readi_ra](../../kernel/fs.c) cập nhật lịch sử sau khi sao chép dữ liệu thành công và nhả buffer đọc theo yêu cầu. Khi offset không liên tục, kernel bắt đầu chuỗi mới. Đọc thêm trong cùng block giữ nguyên số block tuần tự. Sang block liền kề mới tăng bộ đếm.

V5 dùng `READ_AHEAD_BLOCKS=2`. Ví dụ tệp có sáu block logic đánh số từ 0 đến 5, tất cả đã có ánh xạ và cache còn chỗ.

| Thao tác | Kết quả |
|---|---|
| Đọc hai nửa liên tiếp của block 0 | Chỉ ghi nhận một block |
| Đọc tiếp block 1 | Đủ ngưỡng, thử nạp block 2 và 3. Nếu thành công, biên phải bằng 4 |
| Đọc block 2 | Block 3 vẫn trong cửa sổ, chưa nạp lại |
| Đọc block 3 | Mở cửa sổ kế tiếp cho block 4 và 5 |
| Đọc hết block 5 | Không có block 6 để nạp. Lần đọc bắt đầu tại EOF trả về 0 và xóa lịch sử |

## Ánh xạ và giới hạn tệp

`bmap_lookup_ra` kiểm tra cả `MAXFILE` và số block tính từ kích thước inode, tính cả block cuối chưa đầy. Đường này chỉ tra địa chỉ đã tồn tại. Với vùng gián tiếp, kernel dùng `bread_ra` đọc block chỉ mục rồi `brelse` sau khi lấy địa chỉ. Nếu thiếu ánh xạ hoặc cache hết chỗ, kernel có thể bỏ qua phần đọc trước.

## Ghép hai block

Hai block liền kề trong tệp có thể nằm cách xa nhau trên đĩa. Khi địa chỉ vật lý thứ hai đúng bằng địa chỉ đầu cộng một, [prefetch_pair](../../kernel/bio.c) thử giữ hai buffer.

1. Kernel lấy tham chiếu và khóa ngủ của buffer đầu. Nếu không có chỗ, hàm trả về 0.
2. Kernel lấy tham chiếu cho buffer thứ hai rồi dùng [tryacquiresleep](../../kernel/sleeplock.c). Nếu khóa bận, kernel bỏ tham chiếu tạm của buffer thứ hai và tiếp tục với buffer đầu.
3. Khi cả hai buffer đều cần dữ liệu, [virtio_disk_read_pair](../../kernel/virtio_disk.c) gửi một yêu cầu chứa hai vùng dữ liệu. Nếu chỉ một block thiếu, kernel đọc riêng block đó. Nếu cả hai đã hợp lệ thì không cần I/O.
4. Kernel nhả buffer theo thứ tự luồng đọc. Hàm trả về số block đã xử lý để điều chỉnh cửa sổ. Với địa chỉ vật lý rời nhau, `readi_ra` dùng đường đọc từng block.

Đọc trước vẫn đồng bộ. Tải đọc ngẫu nhiên hoặc hệ thống chịu áp lực cache có thể không hưởng lợi từ việc nạp thêm dữ liệu.

## Kiểm thử và kết quả

D07 và D08 kiểm tra EOF và ranh giới direct/indirect. R08 so sánh trace C0/C1. K09 kiểm tra đường bỏ qua khi cache đầy. Lệnh `ra` trong [bản demo](../../demo/README.md) lần lượt tắt và bật đọc trước cho tiến trình đo.

[P02 chính thức](../../results/20261219-main-b70e46e/README.md) dùng 10 mẫu mỗi cấu hình. Trung vị thời gian giảm từ 24 xuống 20 tick trên 1 CPU và từ 33 xuống 25 tick trên 4 CPU. Số yêu cầu đọc đĩa giảm từ 19.598 xuống 10.198 trên cả hai cấu hình. [Log demo](../../results/demo/demo-26122.log#L317-L324) có cửa sổ đo riêng, vì vậy các con số có thể khác.

[Ma trận 21 mã](../../tests/README.md#ma-trận-21-mã) · [Kết quả demo](../../results/demo/README.md) · [Bản trước khi hợp nhất](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/read-ahead.md)
