# Nghiệm thu 4 CPU · Đồng Xuân Quang

Ngày 06/12/2026. Quang phụ trách B02, B03, K01, K03, K09, P01 và P04. B01 là ca chung. Các tệp dưới đây ghi những lần chạy QEMU riêng của phần Quang. Bộ số liệu gồm 12 ca stock, 6 kết quả kiểm tra kernel, 30 lượt stress tại 4 CPU và 40 mẫu benchmark. Phụ lục có thêm 30 lượt stress tại 1 CPU.

## Mã nguồn đã chạy

- **B0** dùng [commit nền của dự án](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/59f4752ab02310127774058d8243e05697a10105) `59f4752ab02310127774058d8243e05697a10105`. Tag bàn giao `xv6-b0-26122` trỏ tới đúng commit này.
- **C0 và C1** dùng cùng [commit tích hợp](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/37f1a66c573cfb57fffbe75e3ec80e0f10942d4e) `37f1a66c573cfb57fffbe75e3ec80e0f10942d4e`. Đây là đầu `main` khi bắt đầu đo. C0 dùng `RA=0`, C1 dùng `RA=1` và giới hạn hai block. Test K bật `SELFTEST` và `K01`. Các phép đo hiệu năng tắt cả hai.
- **Nguồn MIT.** Cây mã nhập ban đầu của dự án tại `f4939d6` trùng toàn bộ cây tại [MIT xv6-riscv f780d78](https://github.com/mit-pdos/xv6-riscv/commit/f780d7850765d74cbdcd1fff4b822d8829f7c9bd), cùng Git tree `9ed62de392d69682eb2a34fbbb2f84d35d44eefd`. Các thư mục `kernel`, `user`, `mkfs` và `Makefile` của B0 cũng trùng. `git describe --tags` bên MIT trả về `xv6-riscv-rev5-85-gf780d78`, tức 85 commit sau tag `xv6-riscv-rev5`.
- **Máy chạy.** Linux x86-64, QEMU 10.0.13, GCC RISC-V 14.2.0, 128 MiB RAM cho mỗi máy ảo. Mỗi lần boot dùng snapshot riêng. Log ghi SHA, cờ, lệnh thực và kết quả. Ở 4 CPU, runner kiểm tra đủ hart 1, 2, 3 khởi động cùng hart 0 và bắt được shell xv6. [Môi trường stock](stock/environment.json) · [môi trường benchmark](bench/environment.json).

## Ma trận của Quang ở 4 CPU

Mỗi dòng ứng với một mã và cấu hình. Với P01/P04, 10 mẫu gồm 5 boot, mỗi boot có một pha cold và một pha warm. Ảnh chụp cửa sổ xem các dòng trích nguyên văn từ raw log, có số dòng để đối chiếu.

| Ca | Bản | Phụ trách | SHA | Kết quả | Minh chứng đại diện |
|---|---|---|---|---|---|
| B01 | B0 | Đồng Xuân Quang | `59f4752ab023` | PASS 1/1 | [Log](stock/59f4752ab023-B0-B01-cpus4-run01.log) · [Ảnh](stock/59f4752ab023-B0-B01-cpus4-run01.png) · [Build](stock/59f4752ab023-B0-build-stock.log) |
| B01 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C0-B01-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C0-B01-cpus4-run01.png) · [Build](stock/37f1a66c573c-C0-build-stock.log) |
| B01 | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C1-B01-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C1-B01-cpus4-run01.png) · [Build](stock/37f1a66c573c-C1-build-stock.log) |
| B02 | B0 | Đồng Xuân Quang | `59f4752ab023` | PASS 1/1 | [Log](stock/59f4752ab023-B0-B02-cpus4-run01.log) · [Ảnh](stock/59f4752ab023-B0-B02-cpus4-run01.png) |
| B02 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C0-B02-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C0-B02-cpus4-run01.png) |
| B02 | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C1-B02-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C1-B02-cpus4-run01.png) |
| B03 | B0 | Đồng Xuân Quang | `59f4752ab023` | PASS 1/1 | [Log](stock/59f4752ab023-B0-B03-cpus4-run01.log) · [Ảnh](stock/59f4752ab023-B0-B03-cpus4-run01.png) |
| B03 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C0-B03-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C0-B03-cpus4-run01.png) |
| B03 | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C1-B03-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C1-B03-cpus4-run01.png) |
| K01 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](kernel/37f1a66c573c-C0-K01-K03-K09-cpus4-run01.log) · [Ảnh](kernel/37f1a66c573c-C0-K01-K03-K09-cpus4-run01.png) |
| K01 | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](kernel/37f1a66c573c-C1-K01-K03-K09-cpus4-run01.log) · [Ảnh](kernel/37f1a66c573c-C1-K01-K03-K09-cpus4-run01.png) |
| K03 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](kernel/37f1a66c573c-C0-K01-K03-K09-cpus4-run01.log) · [Ảnh](kernel/37f1a66c573c-C0-K01-K03-K09-cpus4-run01.png) |
| K03 | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](kernel/37f1a66c573c-C1-K01-K03-K09-cpus4-run01.log) · [Ảnh](kernel/37f1a66c573c-C1-K01-K03-K09-cpus4-run01.png) |
| K09 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](kernel/37f1a66c573c-C0-K01-K03-K09-cpus4-run01.log) · [Ảnh](kernel/37f1a66c573c-C0-K01-K03-K09-cpus4-run01.png) |
| K09 | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](kernel/37f1a66c573c-C1-K01-K03-K09-cpus4-run01.log) · [Ảnh](kernel/37f1a66c573c-C1-K01-K03-K09-cpus4-run01.png) |
| P01 | B0 | Đồng Xuân Quang | `59f4752ab023` | PASS 10/10 | [Log](bench/59f4752ab023-B0-P01-cpus4-run01.log) · [Ảnh](bench/59f4752ab023-B0-P01-cpus4-run01.png) |
| P01 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 10/10 | [Log](bench/37f1a66c573c-C0-P01-cpus4-run01.log) · [Ảnh](bench/37f1a66c573c-C0-P01-cpus4-run01.png) |
| P04 | B0 | Đồng Xuân Quang | `59f4752ab023` | PASS 10/10 | [Log](bench/59f4752ab023-B0-P04-cpus4-run01.log) · [Ảnh](bench/59f4752ab023-B0-P04-cpus4-run01.png) |
| P04 | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 10/10 | [Log](bench/37f1a66c573c-C0-P04-cpus4-run01.log) · [Ảnh](bench/37f1a66c573c-C0-P04-cpus4-run01.png) |
| GRIND | B0 | Đồng Xuân Quang | `59f4752ab023` | PASS 1/1 | [Log](stock/59f4752ab023-B0-GRIND-cpus4-run01.log) · [Ảnh](stock/59f4752ab023-B0-GRIND-cpus4-run01.png) |
| GRIND | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C0-GRIND-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C0-GRIND-cpus4-run01.png) |
| GRIND | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 1/1 | [Log](stock/37f1a66c573c-C1-GRIND-cpus4-run01.log) · [Ảnh](stock/37f1a66c573c-C1-GRIND-cpus4-run01.png) |
| STRESS | B0 | Đồng Xuân Quang | `59f4752ab023` | PASS 10/10 | [Log](stress/59f4752ab023-B0-STRESS-cpus4-run01.log) · [Ảnh](stress/59f4752ab023-B0-STRESS-cpus4-run01.png) |
| STRESS | C0 | Đồng Xuân Quang | `37f1a66c573c` | PASS 10/10 | [Log](stress/37f1a66c573c-C0-STRESS-cpus4-run01.log) · [Ảnh](stress/37f1a66c573c-C0-STRESS-cpus4-run01.png) |
| STRESS | C1 | Đồng Xuân Quang | `37f1a66c573c` | PASS 10/10 | [Log](stress/37f1a66c573c-C1-STRESS-cpus4-run01.log) · [Ảnh](stress/37f1a66c573c-C1-STRESS-cpus4-run01.png) |

Đủ từng lượt và đường dẫn riêng trong [stock/samples.csv](stock/samples.csv), [kernel/samples.csv](kernel/samples.csv), [stress/samples.csv](stress/samples.csv) và [bench/samples.csv](bench/samples.csv).

## Điều kiện PASS

- **B02 và B03.** Chạy nguyên lệnh `usertests`, gồm cả slow tests, đến dòng `ALL TESTS PASSED` và shell. Sau `stressfs`, runner kiểm tra cả năm tệp 10.240 byte, đọc lại từng tệp qua `cat` và so đủ 51.200 byte với ký tự `a` do bản stock ghi.
- **K01, K03, K09.** K01 ép hai hart cùng miss rồi kiểm đúng một cấp phát, một recheck hit và delta demand 2 lookup, 1 miss, 1 hit. K03 ép thay buffer cùng và khác bucket, kiểm khóa cũ và danh sách ánh xạ. K09 pin đủ 30 buffer, gọi trực tiếp `bread_ra()`, kiểm NULL, thêm đúng 1 lookup và 1 skip, mọi bộ đếm khác giữ giá trị trước đó. Kiểm 30 pin vẫn còn, sau đó harness nhả hết và kiểm mọi refcnt về 0 trước khi mở shell. [Patch chỉ dành cho bản self-test](../../../../tests/week07/quang-selftest.patch).
- **Grind stock.** Chốt trước 30 giây, chia ba khoảng 10 giây. Trong từng khoảng, cả worker A và B phải in ít nhất một dấu tiến độ. Mỗi dấu ứng với 500 vòng. Runner dừng VM theo đồng hồ sau khi kiểm chương trình còn chạy, không báo lỗi và chưa về shell. Số A/B từng khoảng nằm trong từng log.
- **Stress có đối chiếu dữ liệu.** Tái sử dụng [d03test của Hải](../../../../user/d03test.c). Ba tiến trình đọc file chung, rồi ba tiến trình đọc file riêng có seed khác nhau. Mỗi tiến trình kiểm từng byte, độ dài và EOF trong 20 vòng. Một boot mới tính là một lượt. B0 bổ sung đúng chương trình user này từ SHA C0/C1 vào ảnh thử.

### Phụ lục stress ở 1 CPU

| Bản | Lượt độc lập | Minh chứng lượt 1 |
|---|---:|---|
| B0 | 10/10 PASS | [Log](stress/59f4752ab023-B0-STRESS-cpus1-run01.log) · [Ảnh](stress/59f4752ab023-B0-STRESS-cpus1-run01.png) |
| C0 | 10/10 PASS | [Log](stress/37f1a66c573c-C0-STRESS-cpus1-run01.log) · [Ảnh](stress/37f1a66c573c-C0-STRESS-cpus1-run01.png) |
| C1 | 10/10 PASS | [Log](stress/37f1a66c573c-C1-STRESS-cpus1-run01.log) · [Ảnh](stress/37f1a66c573c-C1-STRESS-cpus1-run01.png) |

## P01 · Thông lượng của bốn tiến trình

Bốn tệp 16 KiB, 64 lượt đọc mỗi tệp, tổng 4 MiB đã kiểm trong mỗi mẫu. Cold là lượt đầu sau khi boot. Warm lặp ngay trên cùng máy ảo. P01 dùng kernel thường. Đồng hồ monotonic của host đo từ lệnh `go` đến `W6 END`. Mỗi ô trung bình ± s dùng độ lệch chuẩn mẫu (mẫu số n−1).

| Bản | Pha | n | Thời gian, s (TB ± s) | MiB/s (TB ± s) | MiB/s (trung vị) |
|---|---|---:|---:|---:|---:|
| B0 | cold | 5 | 1,254 ± 0,062 | 3,197 ± 0,167 | 3,140 |
| B0 | warm | 5 | 1,213 ± 0,054 | 3,304 ± 0,154 | 3,251 |
| C0 | cold | 5 | 1,205 ± 0,044 | 3,322 ± 0,121 | 3,343 |
| C0 | warm | 5 | 1,188 ± 0,070 | 3,375 ± 0,200 | 3,320 |

## P04 · Tranh chấp ở từng loại khóa

Mỗi acquire thành công tăng `acquires` một đơn vị. Mỗi lần test-and-set gặp khóa bận tăng `failed` một đơn vị. Snapshot đầu và cuối bao quanh bài đọc. Bảng cho số lần của mỗi mẫu, gộp đủ 5 mẫu ở từng pha. Hàng tổng cộng các khóa trong từng mẫu trước khi tính thống kê.

| Bản / khóa | Pha | Acquires (TB ± s) | Failed (TB ± s) | Failed (trung vị) |
|---|---|---:|---:|---:|
| B0 / global | cold | 14.592,0 ± 0,0 | 23.665,2 ± 4.615,7 | 25.009 |
| B0 / global | warm | 14.592,0 ± 0,0 | 17.774,2 ± 2.938,5 | 17.828 |
| C0 / bucket | cold | 77.152,4 ± 225,0 | 203.998,8 ± 33.326,7 | 215.202 |
| C0 / bucket | warm | 73.288,4 ± 3.661,5 | 248.909,4 ± 114.869,0 | 192.146 |
| C0 / eviction | cold | 4.468,6 ± 16,1 | 62.382,4 ± 8.367,7 | 59.886 |
| C0 / eviction | warm | 4.192,6 ± 261,5 | 81.570,0 ± 30.954,3 | 71.816 |
| C0 / lru_clock | cold | 7.289,4 ± 1,5 | 4.359,2 ± 3.988,4 | 3.358 |
| C0 / lru_clock | warm | 7.290,0 ± 1,6 | 2.770,2 ± 3.543,9 | 1.803 |
| C0 / total | cold | 88.910,4 ± 241,6 | 270.740,4 ± 43.264,8 | 276.853 |
| C0 / total | warm | 84.771,0 ± 3.922,3 | 333.249,6 ± 142.980,3 | 256.390 |

B0 dùng khóa global. C0 dùng nhóm khóa bucket, khóa eviction và đồng hồ LRU chung. Số vòng thử phụ thuộc lịch chạy và số lần lấy khóa. P04 đo bằng kernel có gắn bộ đếm, nên chỉ P01 được dùng làm nguồn cho biểu đồ thông lượng.

| Bản | Pha | Thời gian trung vị P01 (s) | Thời gian trung vị P04 (s) | Chênh lệch quan sát |
|---|---|---:|---:|---:|
| B0 | cold | 1,274 | 1,393 | 9,4% |
| B0 | warm | 1,231 | 1,317 | 7,0% |
| C0 | cold | 1,197 | 1,384 | 15,7% |
| C0 | warm | 1,205 | 1,323 | 9,8% |

[CSV có trung bình, độ lệch chuẩn mẫu, trung vị, min và max](bench/statistics.csv). Chênh lệch thời gian gồm chi phí đo và dao động QEMU. Tệp log chứa từng mẫu, gồm cả cold và warm.

## Đóng góp và chạy lại

- [Runner nghiệm thu và patch K01/K09](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/958f357e88179c0bd5d8ce12a6953790eafecd39) · [chuyển demo sang 4 CPU](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/03c5df6986f7cd90d522158cd1524ea810d523f3).
- [Dữ liệu đã chạy](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/2d847ece978d09e89897bc9d2e39b2f7bc30d9f1) · [script tính bảng](../../../../scripts/quang_bang_so.py) · [lời trình bày, lệnh demo và Q&A](../../../../slides/quang-demo.md).
- Từ thư mục gốc, chọn tên thư mục mới cho mỗi lần chạy. Nếu chạy bù, đặt `--first-run` thành số tiếp theo, giữ nguyên cả log lỗi của đợt trước. Máy Ubuntu dùng `riscv64-unknown-elf-gcc` có thể đặt `TOOLPREFIX=riscv64-unknown-elf-`.

~~~bash
python3 scripts/quang_cpus4.py --suite stock --output /tmp/quang-stock-01
python3 scripts/quang_cpus4.py --suite kernel --output /tmp/quang-kernel-01
python3 scripts/quang_cpus4.py --suite stress --output /tmp/quang-stress-01
python3 scripts/quang_cpus4.py --suite bench --output /tmp/quang-bench-01
python3 scripts/quang_bang_so.py /tmp/quang-bench-01/samples.csv
~~~

Riêng B01 trên máy cá nhân dùng `--suite boot`. Chạy `python3 scripts/quang_anh_log.py` với ba đường dẫn log B01 để lưu ảnh cùng tên. Các kết quả trên thuộc máy Linux chạy QEMU ghi trong metadata. SHA nghiệm thu chung và buổi tập 20 phút do cả nhóm xác nhận.
