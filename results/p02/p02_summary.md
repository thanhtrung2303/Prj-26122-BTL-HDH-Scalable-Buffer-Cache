# Tổng hợp kết quả benchmark P02 — Buffer cache và read-ahead

Trên 4 CPU, bật read-ahead làm thời gian trung vị tăng từ **96 lên 137 tick (+42,71%)**. Demand hit rate tăng từ 74,94% lên 98,98%, trong khi tổng số lượt đọc đĩa vẫn là 19.598 ở từng mẫu.

## 1. Mục tiêu kiểm thử

So sánh C0 (tắt read-ahead, `RA=0`) và C1 (bật read-ahead, `RA=1`) khi xv6 đọc tuần tự cùng một file. Ba chỉ số chính là thời gian hoàn thành workload, tỷ lệ tìm thấy buffer trong cache khi có yêu cầu đọc và số lượt đọc đĩa theo từng đường đọc.

## 2. Cấu hình, workload và xác thực log

| Thông số | Bộ kết quả 4 CPU |
|---|---|
| Source SHA (`git_commit` trong log) | `2c5d118db4bd65725c0a56b3c2fcadbef6423d6a` |
| SHA-256 của `user/p02bench.c` (`benchmark_sha256`) | `6ec64d1679808f2885006310470a9dbd0b98ec6b1f2934c7305ce85f9cd62eba` |
| Máy ảo | QEMU RISC-V, 4 CPU, RAM 128 MiB |
| File và kích thước mỗi lần đọc | `p02data`, 98.304 byte (96 KiB), đọc từng 512 byte |
| Workload mỗi mẫu | 200 lần mở file, đọc tuần tự đến EOF và đóng file, tổng cộng 19.660.800 byte |
| Mẫu hợp lệ | 5 C0 và 5 C1, mỗi cấu hình có đủ lượt 1–5 |

Kiểm kê tại `results/p02/` trước khi dọn có 20 raw log P02. Trong 10 log mới ngày 05/12/2026, từng log đều ghi `CPUS: 4`, lệnh QEMU có `-smp 4` và cờ biên dịch `READ_AHEAD_ENABLED` khớp với `RA`. Cả 10 mẫu có cùng hai mã băm trên, có `P02_RESULT`, `passes: 200`, `bytes_read: 19660800`, `qemu_status: 0` và `benchmark_status: PASS`. Số log 4 CPU lỗi hoặc bị loại là **0**.

Bộ cũ ngày 29/11/2026 gồm 10 log có cả `CPUS: 3` và `-smp 3`, ở commit `bde8afc85922f103066e27c830fb75f0643d63cc`. Các thống kê bên dưới chỉ dùng bộ 4 CPU. Cả 20 log đều xác định được số CPU, hai nguồn thông tin khớp nhau ở từng log.

## 3. Kết quả đo

### 3.1. Thời gian từng lượt

Mỗi liên kết trong bảng dẫn tới raw log của một mẫu. Giờ đo lấy từ trường `timestamp` ngày 05/12/2026.

| Lượt | Giờ C0 | C0 (tick) | Giờ C1 | C1 (tick) |
|---:|---:|---:|---:|---:|
| 1 | 18:07:18 | [84](C0_cpus4_run1.log) | 18:14:23 | [112](C1_cpus4_run1.log) |
| 2 | 21:02:26 | [87](C0_cpus4_run2.log) | 21:02:51 | [127](C1_cpus4_run2.log) |
| 3 | 21:03:16 | [96](C0_cpus4_run3.log) | 21:03:41 | [138](C1_cpus4_run3.log) |
| 4 | 21:04:06 | [97](C0_cpus4_run4.log) | 21:04:31 | [140](C1_cpus4_run4.log) |
| 5 | 21:04:56 | [97](C0_cpus4_run5.log) | 21:05:21 | [137](C1_cpus4_run5.log) |

| Thống kê `elapsed_ticks` | C0 | C1 |
|---|---:|---:|
| Trung bình | 92,2 | 130,8 |
| Trung vị | 96 | 137 |
| Min–max | 84–97 | 112–140 |

Thay đổi thời gian trung vị so với C0 bằng `(C1 − C0) / C0 × 100%` = (137 − 96) / 96 × 100% ≈ **+42,71%**.

### 3.2. Cache lookup và số lượt đọc đĩa

Các bộ đếm dưới đây giống nhau ở cả 5 mẫu của từng cấu hình. Mỗi ô là giá trị **trên một mẫu**.

| Chỉ số | C0 | C1 |
|---|---:|---:|
| Demand lookups | 78.200 | 78.200 |
| Demand lookup hits | 58.602 | 77.402 |
| Demand lookup misses | 19.598 | 798 |
| **Demand hit rate** | **74,94%** | **98,98%** |
| Demand disk reads | 19.598 | 798 |
| Read-ahead lookups | 0 | 142.000 |
| Read-ahead lookup hits | 0 | 123.200 |
| Read-ahead lookup misses | 0 | 18.800 |
| Read-ahead skips | 0 | 0 |
| Read-ahead disk reads | 0 | 18.800 |
| **Total disk reads** | **19.598** | **19.598** |

Demand hit rate bằng `demand_lookup_hits / demand_lookups × 100%`. Mẫu số là 78.200 ở cả hai cấu hình. Tử số tăng 18.800 khi bật read-ahead, tương ứng **+24,04 điểm phần trăm**.

Đối chiếu từng log cho thấy `demand_disk_reads + read_ahead_disk_reads = total_disk_reads` đúng ở **10/10 mẫu**. Cả 5 mẫu C0 ghi 19.598 + 0 = 19.598. Cả 5 mẫu C1 ghi 798 + 18.800 = 19.598.

## 4. Phân tích

- **Demand hit rate.** Với cùng số demand lookups, C1 tìm thấy buffer trong cache thêm 18.800 lần mỗi mẫu. Demand disk reads giảm đúng 18.800 lượt, tương ứng 95,93%.
- **Tổng lượt đọc đĩa.** Ở C1, đường read-ahead thực hiện 18.800 lượt đọc, bù đúng phần giảm trên đường demand. Read-ahead chuyển phần lớn việc đọc đĩa sang bước nạp trước. Tổng theo bộ đếm giữ nguyên.
- **Thời gian.** C1 mất thêm 41 tick theo trung vị. Ngay cả mẫu C1 nhanh nhất (112 tick) cũng lâu hơn mẫu C0 chậm nhất (97 tick). C1 có thêm 142.000 lookup trên đường read-ahead mỗi mẫu. Log chỉ đếm các thao tác này, nên chưa xác định được chúng đóng góp bao nhiêu vào chênh lệch thời gian.

## 5. Lưu ý khi diễn giải

`elapsed_ticks` là hiệu hai lần gọi `uptime()` quanh 200 lượt quét file. Giai đoạn tạo file và lần gọi `cachestat()` sau vòng đo nằm ngoài khoảng này. Demand hit chỉ ghi nhận tìm thấy buffer trong cache. Tổng disk reads là tổng hai bộ đếm của benchmark. Các kết luận thời gian dùng đơn vị tick của xv6.

## 6. Kết luận

Với workload P02 trên 4 CPU ở SHA đã ghi, bật read-ahead giúp nhiều yêu cầu đọc tìm thấy buffer trong cache hơn. Tổng số lượt đọc đĩa mỗi mẫu giữ nguyên và cả 5 mẫu C1 đều hoàn thành chậm hơn C0.
