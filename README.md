# Đề tài 26122 — Scalable Buffer Cache with Read-ahead

Bài tập lớn Hệ điều hành, học kỳ 20261. Nhóm cải tiến bộ đệm khối của xv6-riscv để giảm tranh chấp khóa khi nhiều tiến trình đọc tệp và giảm số yêu cầu I/O khi đọc tuần tự.

**Kết quả ngày 19/12/2026** · [Đo hiệu năng trên 1 và 4 CPU](results/20261219-main-b70e46e/README.md) · [Demo đạt 8/8](results/demo/README.md) · [Ma trận 21 mã](tests/README.md#ma-trận-21-mã) · [Thiết kế V5](docs/design.md)

## Kiến trúc

V5 phân 30 buffer vào 97 bucket. Khóa riêng cho từng bucket cho phép các tiến trình tra cứu đồng thời. Khi cần thay thế, kernel chọn buffer rỗi theo timestamp và kiểm tra lại ánh xạ dưới khóa. Với chuỗi đọc tuần tự, hai block vật lý liền nhau có thể được nạp bằng một yêu cầu VirtIO.

## Chạy trên Ubuntu

Cần QEMU RISC-V từ 7.2, GCC và binutils RISC-V, GCC cho máy host, Git, Make, Perl, Python 3 và bc. Nếu bản Ubuntu của bạn tách gói theo kiến trúc, dùng `qemu-system-riscv` thay cho `qemu-system-misc`.

```bash
sudo apt update
sudo apt install git build-essential perl python3 bc qemu-system-misc gcc-riscv64-linux-gnu binutils-riscv64-linux-gnu
qemu-system-riscv64 --version
riscv64-linux-gnu-gcc --version
git clone https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache.git
cd Prj-26122-BTL-HDH-Scalable-Buffer-Cache
make demo CPUS=1
```

Khi xv6 hiện dấu nhắc `$`, gõ từng lệnh và chờ dấu nhắc trở lại.

| Lệnh trong xv6 | Quan sát |
|---|---|
| `cread` | Ba tiến trình đọc tệp chung rồi tệp riêng trong 20 vòng |
| `lru` | Kết quả kiểm thử lúc khởi động và kiểm tra lựa chọn buffer ngay tại shell |
| `perf` | Thông lượng P01, số lần thử khóa thất bại P04 và bảng tham khảo từ lần đo trước |
| `ra` | Số tick, yêu cầu đọc đĩa và số lần đọc theo cặp khi tắt/bật đọc trước |

Nhấn **Ctrl+A**, thả rồi nhấn **X**. Chạy `make demo CPUS=4` trên Ubuntu và lặp lại. K01 cần hai hart nên bỏ qua trên 1 CPU. [Hướng dẫn demo](demo/README.md) giải thích từng dòng kết quả.

| Mục đích | Lệnh trên Ubuntu |
|---|---|
| Tự chạy bốn kịch bản trên cả hai cấu hình | `make demo-check` |
| Chạy bộ kiểm thử hồi quy C0/C1 trên 4 CPU | `make test` |
| Khởi động bản xv6 thông thường | `make qemu CPUS=4` |
| Đo lại P01, P02 và P04 | [Quy trình benchmark](tests/README.md#đo-hiệu-năng) |

Bản demo tạo ảnh đĩa trong thư mục tạm. Khi đổi cờ biên dịch cho bản thường, hãy lưu dữ liệu cần giữ trước khi chạy `make clean` vì lệnh này xóa `fs.img`. Xem [log môi trường](reports/week-01/evidence/quang-environment.txt) và [lần khởi động đầu tiên](reports/week-01/evidence/quang-build-boot.log).

## Kết quả hiệu năng

Nhóm đo 10 mẫu mỗi điểm trên [V5 tại b70e46e](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/b70e46eacad3eb36f786e135daf056d8bf0f0c92). P01 và P04 so sánh B0 với V5 khi tắt đọc trước. P02 so sánh tắt (C0) và bật (C1) trên cùng V5.

| Chỉ số | 1 CPU | 4 CPU |
|---|---:|---:|
| P01 trung bình, cache lạnh (MiB/s) | 3,906 → 7,758 | 4,188 → 8,761 |
| P01 trung bình, cache ấm (MiB/s) | 4,778 → 9,824 | 4,430 → 8,822 |
| P02 trung vị (tick) | 24 → 20 | 33 → 25 |
| P02 yêu cầu đọc đĩa | 19.598 → 10.198 | 19.598 → 10.198 |
| P04 trung bình, cache lạnh (lần thử thất bại) | 0 → 0 | 9.932,1 → 1.520,1 |
| P04 trung bình, cache ấm (lần thử thất bại) | 0 → 0 | 9.419,6 → 1.247,6 |

Trên 4 CPU, P04 giảm 84,70% khi cache lạnh và 86,76% khi cache ấm. Trên 1 CPU, giá trị nền bằng 0 nên không tính tỷ lệ giảm. P01 khi cache ấm trên 4 CPU thấp hơn trên 1 CPU. [Bảng B0/V4/V5](results/20261219-main-b70e46e/perf/summary.md) ghi cả những trường hợp V5 chậm hơn V4.

## Thành viên và minh chứng

| Thành viên | MSSV | Đóng góp và PR |
|---|---|---|
| Đồng Xuân Quang | 20233603 | Hash bucket, giữ chỗ buffer và đo tranh chấp khóa [#32](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/32) |
| Nguyễn Thành Trung | 20233680 | Timestamp LRU, thống kê [#31](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/31), tổng hợp hiệu năng [#34](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/34) và tích hợp demo [#35](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/35) |
| Nguyễn Xuân Hải | 20233383 | Đọc trước theo cặp và kiểm thử dữ liệu [#33](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/33) |

## Tài liệu bàn giao

| Câu hỏi | Tài liệu |
|---|---|
| Đề tài yêu cầu gì và còn giới hạn nào? | [Yêu cầu R01–R06](docs/requirements.md) |
| Kernel quản lý buffer thế nào? | [Tổng quan](docs/design.md) · [Thiết kế chi tiết V5](docs/design/README.md) |
| Ai phụ trách từng phần? | [Phân công, PR và nguồn cho báo cáo](docs/contributions.md) |
| Làm sao kiểm thử và tái lập benchmark? | [Hướng dẫn kiểm thử](tests/README.md) |
| Trình diễn trước lớp thế nào? | [Bốn kịch bản và câu hỏi](demo/README.md) |
| Số liệu và log gốc ở đâu? | [Chỉ mục kết quả](results/README.md) |
| Nhóm sử dụng nguồn nào? | [Tài liệu tham khảo](docs/references.md) |

## Quy trình đóng góp

Cập nhật `main` bằng `git pull --ff-only origin main` khi đang ở nhánh `main`. Tạo nhánh riêng cho từng nhiệm vụ, chạy kiểm thử liên quan rồi mở PR kèm log và SHA. Một thành viên khác rà soát trước khi merge. Gắn liên kết PR vào thẻ Trello tương ứng.

## Liên kết nhóm

- Trello: https://trello.com/b/rMe3J4Uu/project-26122-buffer-cache-xv6
- Figma/FigJam: https://www.figma.com/board/XfyWpGJ6HHEUFiIF6UFkwP/Project-26122-%E2%80%94-Lu%E1%BB%93ng-%C4%91%E1%BB%8Dc-buffer-cache-xv6?node-id=12-133&t=6CLENMT9h0baHPKa-0
- [Nguồn tham khảo](docs/references.md).

## Nguồn gốc và giấy phép

Dự án phát triển từ [MIT xv6-riscv](https://github.com/mit-pdos/xv6-riscv).

Tham khảo [README gốc](README) và [LICENSE](LICENSE). Tài liệu nhóm phải ghi rõ nội dung tham khảo và phần tự phát triển.
