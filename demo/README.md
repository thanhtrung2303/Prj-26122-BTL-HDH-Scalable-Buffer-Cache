# Bốn kịch bản demo xv6 – đề tài 26122

Đã kiểm tra 8/8 kịch bản trên 1 và 4 CPU. [Xem từng đoạn log và kết quả](../results/demo/README.md) · [Kịch bản trình bày](../slides/README.md).

## Chạy tương tác

Từ thư mục gốc của repo trên Ubuntu đã cài bộ công cụ xv6, chạy `make demo CPUS=1`.
Đợi dòng `26122 | V5 DEMO | CPU=1` và dấu nhắc `$`. Gõ từng lệnh, chờ dấu nhắc trở lại trước khi chạy lệnh tiếp theo.

```sh
cread
lru
perf
ra
```

Nhấn **Ctrl+A**, thả ra rồi nhấn **X** để thoát QEMU. Chạy `make demo CPUS=4` và lặp lại bốn lệnh. Không cần `make clean`.

| Lệnh | Nội dung | Dấu hiệu cần xem |
|---|---|---|
| `cread` | D03, ba tiến trình đọc chung rồi đọc các tệp riêng | Hai dòng PASS cho shared/separate và `D03 PASS: all tests (20 rounds)` |
| `lru` | Xem kết quả kiểm thử kernel lúc boot và đối chiếu nạn nhân LRU với phép quét toàn bộ cache lúc gọi lệnh | K03, K05, K06, K07, K09 và LIVE PASS. K01 cần hai hart nên SKIP với 1 CPU và phải PASS với 4 CPU |
| `perf` | Tắt đọc trước cho các tiến trình đo. Bốn tiến trình đọc 4 MiB tổng cộng mỗi lượt. Đo hai lượt P01 rồi hai lượt P04 | Bốn dòng DATA PASS. P01 tính MiB/s theo bộ đếm thời gian QEMU virt 10 MHz. P04 đếm số lần thử lấy khóa thất bại. Với 1 CPU, giá trị 0 là bình thường |
| `ra` | So sánh đọc tuần tự OFF và ON trong cùng lần boot. Mỗi chế độ kiểm tra từng byte khi làm nóng, sau đó đọc 96 KiB × 200 lần | OFF có lookups_ra bằng 0. ON có triggers, lookups_ra và paired_IO dương. Kiểm tra dòng PASS cuối |

`lru` chỉ đọc trạng thái khi chạy ở shell. Các kiểm thử cần ghim toàn bộ cache chỉ chạy khi boot.
`ra` đặt lại thống kê cache nên hãy chạy riêng từng lệnh. Số tick và số lần tranh chấp có thể thay đổi theo lịch chạy của QEMU.

## Tự kiểm tra và lưu log trên Ubuntu

```bash
set -o pipefail
make demo-check 2>&1 | tee ~/demo-26122.log
```

Cần thấy cả `DEMO PASS CPUS=1` và `DEMO PASS CPUS=4`. Nếu muốn kiểm tra riêng một cấu hình, chạy `python3 -u demo/run.py --check 4` hoặc thay 4 bằng 1.

## Phạm vi minh chứng

Các dòng phía sau `ARCHIVE ONLY` trong `perf` là trung vị của 10 lần đo mỗi pha lấy từ [PR #34](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/34) cho B0 và V5 tại commit b70e46e. Phần đo trực tiếp dùng cùng một lần boot và bộ đếm trong bản demo. Hai lượt first/repeat không tương đương quy trình cold/warm của bộ đo chính thức. Dùng [kết quả trên main](../results/20261219-main-b70e46e/perf/summary.md) cho báo cáo P01, P02, P04. Lệnh `lru` kiểm tra tính đúng của LRU, không đo P02.

## Cách build

Runner sao chép mã nguồn sang thư mục tạm, áp dụng lần lượt bản vá đếm khóa tuần 6, kiểm thử tuần 7 rồi `demo/hooks.patch`. Bản demo dùng SELFTEST=1, RA=1 và syscall riêng cho các phép đo. Runner tạo ảnh đĩa nhỏ với các lệnh demo, chạy QEMU với snapshot và dọn thư mục tạm khi thoát. Các thay đổi trong xv6 không tồn tại qua lần khởi động sau. `make qemu`, `make test` và bộ đo chính thức vẫn dùng mã nguồn thông thường. Nếu bản vá báo lỗi, kiểm tra các thay đổi cục bộ trong kernel và user trước khi chạy lại.
