# Demo P01/P04 ở 4 CPU · Đồng Xuân Quang

> Tài liệu tuần 7. Khi bảo vệ V5, dùng [kịch bản 1 và 4 CPU](README.md) và [bảng đối chứng sau tích hợp](../results/20261219-main-b70e46e/README.md).

Dành khoảng bốn phút trong buổi tập 20 phút của nhóm. Mở Terminal và [bảng kết quả 4 CPU](../results/week07/cpus4/quang/summary.md). Terminal chiếu từng lượt đo. Các số dùng để so sánh B0 với C0 trong bảng là trung vị của năm lượt.

## Mở demo

Từ thư mục gốc, chạy lệnh đầu để chiếu log đã lưu ngay. Lệnh thứ hai build và đo lại một lượt trên QEMU, dùng thư mục log mới. Có thể khởi động live trước khi bắt đầu nói.

~~~bash
python3 scripts/quang_demo.py replay
python3 scripts/quang_demo.py live
~~~

Chọn ví dụ khác bằng `python3 scripts/quang_demo.py replay --repeat 2` (từ 1 đến 5). Live cần Python 3, Git, Make, GCC, Perl, compiler RISC-V và `qemu-system-riscv64`. Máy chỉ có GCC bare-metal dùng `TOOLPREFIX=riscv64-unknown-elf- python3 scripts/quang_demo.py live`. Khi máy chiếu chờ lâu, chuyển sang replay và nói rõ đây là log đã thu.

| Thời gian | Mở trên màn hình | Lời gợi ý |
|---|---|---|
| 0:00–0:20 | Terminal, đầu kết quả `replay` | “Em đo hai điều khi bốn tiến trình đọc đồng thời. Đầu tiên là tốc độ đọc có kiểm từng byte. Sau đó em đếm CPU phải thử lại bao nhiêu lần khi lấy khóa cache.” |
| 0:20–0:55 | Terminal, hai dòng cold và warm của P01 | “Mỗi tiến trình đọc tệp 16 KiB của mình 64 lần. Tổng cộng đúng 4 MiB cho một mẫu. Lượt cold chạy sau boot. Lượt warm lặp ngay trên máy ảo đó. Bốn tệp có 64 block, trong khi cache chứa 30 buffer.” |
| 0:55–1:25 | Bảng P01, cột MiB/s trung vị | “Ở 4 CPU, trung vị cold của B0 là 3,14 và của C0 là 3,34 MiB/s. Ở warm hai giá trị là 3,25 và 3,32. Mỗi giá trị lấy từ năm lần boot.” |
| 1:25–2:00 | Terminal, dòng `global` của P04 B0 | “Ví dụ, CPU thử hai lần đều gặp khóa bận, lần thứ ba lấy được khóa. P04 ghi acquires bằng 1 và failed bằng 2. Mỗi hart đếm riêng, chương trình lấy hiệu hai snapshot.” |
| 2:00–2:45 | Bảng P04, dòng B0/global và C0/total | “B0 chỉ có khóa cache chung. C0 còn dùng các khóa bucket, eviction và đồng hồ LRU. Ở cold, tổng số lần thử thất bại theo trung vị là 25.009 trên B0 và 276.853 trên C0.” |
| 2:45–4:00 | Log lượt 1 của P04 C0, pha cold | “Đây là một lượt cụ thể. Ba dòng LOCK của bucket, eviction và lru_clock cho biết số lần lấy được và số lần thử lại. Tổng failed của C0 cold ở lượt 1 là 310.851. Dòng PASS chứng minh đã kiểm đủ 4.194.304 byte.” |

## Chỉ đúng dòng trên Terminal

1. Ở P01, chỉ dòng B0 cold và số byte. Trong lượt 1, phép tính là 4 MiB / 1,256 giây ≈ 3,18 MiB/s.
2. Ở P04, so sánh B0 global với C0 bucket, eviction và lru_clock. [Mở raw log của ví dụ](../results/week07/cpus4/quang/bench/37f1a66c573c-C0-P04-cpus4-run01.log) để chỉ đúng dòng `W6 PASS bytes=4194304`.
3. Khi chạy live, một lần khởi động cho mỗi tổ hợp cho ra 8 mẫu cold/warm. Một buổi đo đầy đủ chạy 5 lần mỗi tổ hợp, cho 40 mẫu.

## Khi giảng viên hỏi

- **Warm có còn miss không?** Có thể có. Bộ tệp lớn hơn cache nên một số block đã bị thay trước khi đọc lại.
- **Failed có phải thời gian chờ?** Mỗi lần test-and-set gặp khóa bận tạo một lần failed. Muốn biết số giây chờ phải đo thời gian riêng. Đường miss của C0 lấy eviction rồi khóa cả 13 bucket để kiểm tra lại ánh xạ.
- **Vì sao tổng trong bảng khác phép cộng ba trung vị?** Tổng được tính trong từng mẫu. Sau đó mới lấy trung vị của năm tổng.
- **Vì sao kết quả live khác số trong bảng?** Một lượt live chịu dao động lịch chạy của host và QEMU. Khi so sánh B0/C0, mở [bảng trung bình, độ lệch chuẩn và trung vị](../results/week07/cpus4/quang/bench/statistics.csv).
- **Làm sao chứng minh độ đúng?** P01/P04 so từng byte và EOF. Bộ stress riêng khởi động 10 lượt cho từng bản. K09 còn kiểm NULL, delta skips và refcnt khi cache đầy. [Ma trận, log và ảnh theo mã](../results/week07/cpus4/quang/summary.md).
