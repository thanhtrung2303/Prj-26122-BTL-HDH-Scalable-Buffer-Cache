# Tuần 6 · P01 và P04 của Quang

Đo cùng một workload đọc đồng thời theo mục 8 của [kế hoạch kiểm thử](../test_plan.md). B0 là bản gốc xv6 đã dùng ở [baseline tuần 2](../../results/baseline/quang-environment.txt), C0 là bản hash bucket trên SHA tích hợp tuần 5.

| Cấu hình | Commit nguồn | Cấu hình khi đo |
|---|---|---|
| B0 | `59f4752ab02310127774058d8243e05697a10105` | Một khóa `bcache`, 30 buffer |
| C0 | `bde8afc85922f103066e27c830fb75f0643d63cc` | 13 bucket, 30 buffer, tắt read-ahead, self-test và K01 |

## Chạy lại từ thư mục gốc repo

Trên Linux cần Python 3, Git, Make, Perl, GCC của host, trình biên dịch RISC-V và `qemu-system-riscv64`. Dùng bản clone có hai commit nguồn trong lịch sử. Lệnh dưới chạy 5 lượt cho mỗi tổ hợp bài đo, cấu hình và số CPU. Chọn tên thư mục đầu ra mới cho mỗi lần chạy.

```sh
python3 scripts/quang_week06.py --output results/integration/week06-quang-local --repeats 5
```

Mặc định dùng `riscv64-linux-gnu-`. Có thể truyền `--toolprefix riscv64-unknown-elf-` nếu máy dùng bộ công cụ đó. Script checkout riêng bốn bản dựng ở hai SHA chỉ định, rồi kiểm tra P04 có hàm chụp bộ đếm và P01 chạy kernel thường. Mỗi lần boot dùng snapshot riêng của cùng ảnh mkfs. Ảnh đầu vào, kernel, fixture, patch và script có SHA-256 trong `environment.json`.

## Phép đo

- Mỗi lần boot, bốn tiến trình cùng nhận tín hiệu bắt đầu. Mỗi tiến trình đọc tệp riêng 16 KiB theo thứ tự block, mở lại tệp 64 lần. Tổng cộng 4 MiB và 4.096 lần đọc block dữ liệu, ngoài các phép mở tệp, kiểm tra EOF và đóng tệp. Các tệp có mẫu byte phụ thuộc mã tiến trình, block và vị trí. Chương trình kiểm tra số byte, nội dung, EOF và trạng thái từng tiến trình.
- Mẫu cold chạy đầu tiên sau boot. Mẫu warm lặp lại ngay trong cùng máy ảo. Hai mẫu phân biệt trạng thái khởi đầu. Bốn tệp chiếm 64 block dữ liệu, vượt dung lượng cache nên vẫn có thay thế buffer trong cả hai mẫu. Đây là trạng thái cache của xv6. Cache tệp của host có thể đã được làm ấm.
- P01 dùng đồng hồ monotonic trên host. Thời gian từ khi gửi `go` đến khi nhận `W6 END` gồm đánh thức các tiến trình, đọc, kiểm dữ liệu và chờ tiến trình con. MiB/s bằng 4 chia số giây của từng mẫu. Boot, fork, chuẩn bị byte mẫu và in kết quả diễn ra ngoài khoảng đo.
- P04 áp dụng cùng [patch bộ đếm](p04-locks.patch) vào hai SHA. Mỗi hart cộng số lần lấy khóa thành công và số lần thử TAS thất bại. Cả 13 khóa bucket của C0 được cộng cùng nhóm. Hai snapshot bao quanh workload, sau khi tiến trình con sẵn sàng và sau khi các tiến trình đã kết thúc. Bộ đếm bao gồm hoạt động cache toàn hệ thống trong khoảng đó. Chi phí instrumentation được ước lượng bằng chênh lệch trung vị thời gian giữa P04 và P01 ở cùng điều kiện.
- [Patch cấu hình C0](c0.patch) tắt read-ahead ở cả P01 và P04. Khóa LRU clock dùng chung cập nhật thời điểm dùng gần nhất. Khi tra cứu miss, C0 lấy khóa eviction và cả 13 khóa bucket để kiểm tra lại trước khi cấp buffer. Số lần acquire và số lần TAS thất bại cho thấy hai loại chi phí khác nhau.

Mỗi file log chứa nguyên đầu ra UART cho cả hai phase trong một lần boot, lệnh QEMU, cấu hình và thời gian. `samples.csv` có từng mẫu và tên log. `summary.md` có số mẫu PASS và các trung vị. Lỗi, timeout và phase bị bỏ qua sau lỗi đều được giữ trong kết quả. Có thể xem [bộ số liệu tuần 6](../../results/integration/week06-quang/summary.md).
