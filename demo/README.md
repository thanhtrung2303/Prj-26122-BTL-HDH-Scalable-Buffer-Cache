# Bốn kịch bản demo xv6 – đề tài 26122

Đã kiểm tra 8/8 kịch bản trên 1 và 4 CPU. [Xem từng đoạn log và kết quả](../results/demo/README.md) · [Kịch bản trình bày](#kịch-bản-bảo-vệ).

## Hướng dẫn chạy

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


## Kịch bản bảo vệ

Mở hai Terminal và khởi động hai cấu hình ở hai thư mục tạm do runner tạo. Trình diễn từng máy ảo lần lượt để hạn chế nhiễu khi đo.

1. **Quang** giới thiệu [khóa theo bucket](../docs/design/hash-bucket.md), chạy `cread` và chỉ ra hai dòng PASS cho tệp chung và riêng.
2. **Trung** chạy `lru`. Đối chiếu K01 giữa hai cấu hình, giải thích lần nhả cuối ở K06 và phép kiểm tra trực tiếp ở LIVE PASS.
3. **Quang** chạy `perf`. Kiểm tra đủ bốn dòng DATA PASS. Đọc P01 theo MiB/s và P04 theo lần thử khóa thất bại. Tách hai lượt đo trực tiếp khỏi bảng B0/V5 sau `ARCHIVE ONLY`.
4. **Hải** chạy `ra`. Đối chiếu số byte, tick, requests và paired_IO. Giải thích cách một yêu cầu đĩa có thể chuyển hai block.
5. Mở [bảng đo chính thức](../results/20261219-main-b70e46e/README.md) để phân tích P01 khi cache ấm và giới hạn của phép đo trên QEMU.

## Khi giảng viên hỏi về số liệu

- **Vì sao K01 bị bỏ qua?** Một hart không tạo được tình huống hai hart cùng trượt cache. Kiểm tra K01 ở cửa sổ 4 CPU.
- **Vì sao P04 bằng 0 trên 1 CPU?** Trong lần đo này cả B0 và V5 đều không ghi nhận lần thử khóa thất bại. Tỷ lệ giảm chỉ có ý nghĩa khi mẫu nền khác 0.
- **Vì sao số trên màn hình khác báo cáo?** Lượt demo chạy trực tiếp trong cùng phiên xv6. Phần `ARCHIVE ONLY` hiển thị trung vị. Bảng báo cáo dùng trung bình P01/P04 và trung vị thời gian P02.
- **Vì sao tổng số lần thử thất bại khác tổng các trung vị?** Mỗi mẫu cộng số lần thất bại của các nhóm khóa trước. Trung vị của tổng có thể khác tổng các trung vị.
- **Nếu không thể chạy lại?** Dùng [log chia theo từng lệnh](../results/demo/README.md) và nêu rõ thời điểm đo. [Kịch bản của Quang](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/slides/quang-demo.md) dùng bộ số liệu tuần 7.
