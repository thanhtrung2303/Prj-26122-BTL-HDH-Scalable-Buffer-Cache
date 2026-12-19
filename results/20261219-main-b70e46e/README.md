# Kết quả P01, P02 và P04 trên main • 19/12/2026

Nhóm đo sau khi tích hợp PR #31, #32 và #33. Nhãn V5 trong CSV chỉ [commit main b70e46e](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/b70e46eacad3eb36f786e135daf056d8bf0f0c92). Xem [cấu hình và SHA](perf/manifest.json), [tổng hợp](perf/summary.md) và [log Terminal](terminal.log).

QEMU 8.2.2, RAM 128 MiB, GCC RISC-V 13.3.0, 30 buffer, 97 bucket trên main. Mỗi điểm có 10 mẫu. P01 và P04 so với B0 trên cùng mức CPU, cùng pha, dùng hai bản dựng riêng. P02 so sánh C0 tắt và C1 bật đọc trước trên main.

| Chỉ số | 1 CPU | 4 CPU |
|---|---:|---:|
| P01 cold, MiB/s trung bình | 7,758 (+98,58%) | 8,761 (+109,21%) |
| P01 warm, MiB/s trung bình | 9,824 (+105,61%) | 8,822 (+99,14%) |
| P02, trung vị tick C0 → C1 | 24 → 20 (−16,67%) | 33 → 25 (−24,24%) |
| P02, yêu cầu đọc đĩa C0 → C1 | 19.598 → 10.198 | 19.598 → 10.198 |
| P04 cold, số lần thử khóa thất bại trung bình | 0 | 1.520,1 (−84,70%) |
| P04 warm, số lần thử khóa thất bại trung bình | 0 | 1.247,6 (−86,76%) |

P04 trên 1 CPU có giá trị nền 0 nên không tính phần trăm. P01 warm trên 4 CPU thấp hơn trên 1 CPU. Kết quả không chứng minh thông lượng tăng đều theo số CPU.

| CPU | Thống kê | CSV P01 và P04 | CSV P02 |
|---|---|---|---|
| 1 | [Tổng hợp](perf/cpus1/summary.md) | [120 dòng](perf/cpus1/samples.csv) | [40 dòng](perf/cpus1/p02.csv) |
| 4 | [Tổng hợp](perf/cpus4/summary.md) | [120 dòng](perf/cpus4/samples.csv) | [40 dòng](perf/cpus4/p02.csv) |

## Kiểm tra và tái lập

Chạy `sha256sum -c SHA256SUMS` trong thư mục này. Bản công khai thay đường dẫn thư mục cá nhân bằng `$HOME` trong 6 tệp `*-build-P04.log`. Tệp SHA256SUMS.original giữ mã kiểm tra 234 tệp trước khi ẩn đường dẫn. Các CSV và kết quả đo giữ nguyên.

Để tái lập đúng phiên bản, trong bản clone đầy đủ có B0 và V4, dùng thư mục đầu ra mới và chạy từ gốc repo.

```bash
git switch --detach b70e46eacad3eb36f786e135daf056d8bf0f0c92
python3 scripts/perf26122.py --runs 10 --output "$(mktemp -d)/perf"
```

Script do_lai_26122.sh lưu cùng log chọn main mới nhất tại thời điểm chạy.
