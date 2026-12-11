# Nghiệm thu tuần 7 — Nguyễn Thành Trung, QEMU 4 CPU

Lượt nghiệm thu bắt đầu lúc 21:49:16 ngày 05/12/2026 chạy `make test` trên working tree có thay đổi, tại commit `2c5d118db4bd65725c0a56b3c2fcadbef6423d6a`. C0 và C1 dùng cùng bộ đầu vào build, SHA-256 `43693df286533c4e3ce9db6a112ca6ae7adff89813d1a18cfa1f3715a431cfc6`. Mỗi raw log có SHA, git status và cờ cấu hình.

QEMU 8.2.2, GCC riscv64-unknown-elf 13.2.0, GNU Make 4.3. Máy virt có 128 MiB RAM và 4 hart. Mỗi transcript có `CPUS=4` trong metadata và `-smp 4` trong lệnh QEMU. FSSIZE=2.000 block, BSIZE=1.024 byte, NBUF=30, 13 bucket. C0 dùng RA=0, C1 dùng RA=1 với cửa sổ đọc trước tối đa 2 block. Mỗi tổ hợp RA và SELFTEST có thư mục build sạch riêng. Mỗi boot dùng bản sao mới của ảnh test.

## Kết quả lượt nghiệm thu

**C0 đạt 16/16 mục, C1 đạt 16/16 mục.** Lệnh `make test` kết thúc với `MAKE_TEST_EXIT=0`. [Log terminal](trung/make-test-20261205-214916.log) · [Ảnh kết quả](run-20261205-214916-wvgdij3d/make_test.png)

Các ô trạng thái dẫn tới raw log. Các ca từ B02 đến grind dùng bản thường tắt self-test. Các ca từ K05 đến resources dùng bản test. Kernel test S02 gọi trực tiếp đường đọc trước ở cả hai cấu hình.

| Ca | Điều kiện kiểm tra | C0 | C1 |
|---|---|---|---|
| B02 | Stock usertests, đủ quick và slow tests | [PASS](run-20261205-214916-wvgdij3d/C0-self0-usertests.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-usertests.log) |
| B03 | stressfs trở về shell, năm file đều 10.240 byte | [PASS](run-20261205-214916-wvgdij3d/C0-self0-stressfs.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-stressfs.log) |
| B04 | rwtest, ghi rồi mở lại kiểm tra 4.096 byte | [PASS](run-20261205-214916-wvgdij3d/C0-self0-rwtest.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-rwtest.log) |
| D01 | cachecheck, đọc lặp 3 lần và đối chiếu từng byte | [PASS](run-20261205-214916-wvgdij3d/C0-self0-cachecheck.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-cachecheck.log) |
| D02 | cachecheck, 64 block vượt NBUF=30 | [PASS](run-20261205-214916-wvgdij3d/C0-self0-cachecheck.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-cachecheck.log) |
| D03 | d03test, 3 con đọc file chung và riêng, 20 vòng | [PASS](run-20261205-214916-wvgdij3d/C0-self0-d03test.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-d03test.log) |
| D04 | cachecheck, đọc tuần tự theo BSIZE=1.024 byte | [PASS](run-20261205-214916-wvgdij3d/C0-self0-cachecheck.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-cachecheck.log) |
| grind-smoke | Hai worker grind, ít nhất 1.000 vòng mỗi bên | [PASS](run-20261205-214916-wvgdij3d/C0-self0-grind.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self0-grind.log) |
| K05 | Chọn buffer rảnh cũ nhất qua các bucket | [PASS](run-20261205-214916-wvgdij3d/C0-self1-boot.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-boot.log) |
| K06 | Cập nhật timestamp khi nhả tham chiếu cuối | [PASS](run-20261205-214916-wvgdij3d/C0-self1-boot.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-boot.log) |
| K07 | Bên chờ giữ tham chiếu tới khi nhả lần cuối | [PASS](run-20261205-214916-wvgdij3d/C0-self1-boot.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-boot.log) |
| S02 | Cả hai dòng PASS riêng cho read-ahead miss/đọc đĩa và demand hit | [PASS](run-20261205-214916-wvgdij3d/C0-self1-boot.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-boot.log) |
| stats-fixture | Kernel seed cả chín trường ở từng bucket, kiểm tra snapshot và reset | [PASS](run-20261205-214916-wvgdij3d/C0-self1-boot.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-boot.log) |
| cachestat | Con trỏ ngoài miền trả −1, snapshot hợp lệ kế tiếp thành công | [PASS](run-20261205-214916-wvgdij3d/C0-self1-week7check.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-week7check.log) |
| cachereset | Có demand lookup trước reset, snapshot ngay sau reset có cả chín trường bằng 0 | [PASS](run-20261205-214916-wvgdij3d/C0-self1-week7check.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-week7check.log) |
| resources | Free pages và free inodes về đúng giá trị ban đầu | [PASS](run-20261205-214916-wvgdij3d/C0-self1-week7check.log) | [PASS](run-20261205-214916-wvgdij3d/C1-self1-week7check.log) |

Bảng chi tiết theo lần boot nằm trong [summary của lượt đo](run-20261205-214916-wvgdij3d/summary.md). Build log của từng cấu hình:

- C0 — [self-test tắt](run-20261205-214916-wvgdij3d/C0-self0-build.log), [self-test bật](run-20261205-214916-wvgdij3d/C0-self1-build.log).
- C1 — [self-test tắt](run-20261205-214916-wvgdij3d/C1-self0-build.log), [self-test bật](run-20261205-214916-wvgdij3d/C1-self1-build.log).

## Thống kê và tài nguyên

`week7check` chạy khi shell đang chờ, trên ảnh test riêng. Giữa `cachereset()` và `cachestat()` không có mở file, in console, exec hay tiến trình con. Fixture kernel cũng kiểm tra trường hợp cả chín trường đều khác 0 trước reset.

Phép đo tài nguyên đếm trang vật lý trên freelist dưới khóa allocator và inode đĩa có type=0, bỏ inode 0. Cùng tiến trình cha gọi sync trước cả hai snapshot. Ở giữa, một tiến trình con tạo file, ghi 32 × 512 byte rồi đóng và thoát. Cha kiểm tra exit status bằng wait, unlink file rồi mới đo lại. PASS yêu cầu số đầu dương và cả hai chênh lệch bằng 0 ở cùng cấu hình.

| Cấu hình | Tài nguyên | Trước | Sau | Chênh lệch |
|---|---|---:|---:|---:|
| C0 | free_inodes | 170 | 170 | 0 |
| C0 | free_pages | 32533 | 32533 | 0 |
| C1 | free_inodes | 170 | 170 | 0 |
| C1 | free_pages | 32532 | 32532 | 0 |

Cả hai cấu hình thu hồi đủ số trang và inode đã dùng trong workload này. [Ảnh kết quả đo tài nguyên](run-20261205-214916-wvgdij3d/free-pages_free-inodes.png)

## Phạm vi còn thiếu tại lượt chạy ngày 05/12

Cập nhật ngày 08/12: [lượt chạy của Hải](hai/run-20261208-100934-n4fkkxvg/summary.md) đã có D04/D07/D08 trên C0/C1 và [trace R08](hai/r08-20261208-104009-4mqqc90b/summary.md). [Bảng của Quang](quang/summary.md) có stress lặp ở 1 và 4 CPU. Bảng dưới mô tả riêng lượt ngày 05/12.


| Ca | Trạng thái | Phần còn thiếu và cách nối |
|---|---|---|
| D07 đầy đủ (Hải) | CHƯA CHẠY | cachecheck đã đọc lại sau EOF ở file 64 KiB. Thiếu runner cho kích thước 0/1.023/1.024/1.025 byte và kiểm tra đường đọc trước ở biên. |
| D08 đầy đủ (Hải) | CHƯA CHẠY | Kiểm tra nội dung file 64 block đã đi qua NDIRECT=12. Thiếu trace hoặc hook xác nhận đường đọc trước không cấp phát block. |
| Runner grind/stress chuyên biệt (Quang) | CHƯA CHẠY | Nhánh hiện tại chỉ có stock grind chạy vô hạn và stressfs. Hai ca stock đã chạy theo tiêu chí trong bảng. |

Khi có các binary của Hải/Quang, đăng ký UPROGS và thêm lệnh, timeout, dòng PASS cho từng ca vào `NORMAL` trong runner. Với trace kernel, đăng ký vào bản test và đối chiếu trace theo RA; với runner host, thu transcript QEMU và chuyển exit status về `make test`. [Hướng dẫn chạy](../../../tests/README.md)

## Kiểm tra luồng lỗi và các lượt trước

- `make test WEEK07_ARGS=--negative-control` boot C0 với SELFTEST=0 rồi yêu cầu hai dòng PASS S02. Shell lên, QEMU kết thúc, runner ghi S02 FAIL và trả 1, GNU make trả 2 như dự kiến. [Raw log đối chứng âm](negative-20261205-212430-eaxfen76/C0-self0-boot.log)
- Lượt đầu build được nhưng QEMU dùng `-snapshot` và gặp `Could not open temporary file '/var/tmp/…': Read-only file system`. Không ca guest nào chạy được. Runner hiện tạo ảnh riêng trong thư mục build tạm. [Log khởi động](run-20261205-212311-srn3pqj7/C0-self0-usertests.log) · [Trạng thái lượt đầu](run-20261205-212311-srn3pqj7/summary.md)
- Lượt kế tiếp gắn B03 FAIL ở C0/C1 vì các ký tự do năm worker in ra bị xen kẽ. Lượt nghiệm thu chính xác nhận shell trở lại và kích thước của cả năm file sau khi các worker kết thúc. [B03 C0](run-20261205-212327-95jwh07q/C0-self0-stressfs.log) · [B03 C1](run-20261205-212327-95jwh07q/C1-self0-stressfs.log) · [Trạng thái cả lượt](run-20261205-212327-95jwh07q/summary.md)

Các log/ảnh B01 và self-test có từ trước nằm trong [trung/](trung/). Kết quả P02 được giữ ở [summary P02](../../p02/p02_summary.md).
