# Kịch bản bảo vệ P01/P04 của Đồng Xuân Quang

Mở [slide P01/P04](quang-p01-p04.pptx) bằng PowerPoint hoặc LibreOffice Impress. Mỗi slide có lời gợi ý trong **Notes**. Dành khoảng 4 phút cho phần của Quang. Dùng một cửa sổ Terminal ở thư mục gốc repo.

## Khởi động demo

**Khi có QEMU.** Chạy lệnh sau ngay trước slide 1. Demo dùng trình chạy đã nộp ở tuần 6, build lại kernel và tự điều khiển shell xv6. Đường dẫn tới thư mục log mới xuất hiện ngay khi bắt đầu. Lệnh cần Python 3, Git, Make, Perl, GCC, bộ biên dịch RISC-V và `qemu-system-riscv64` trên Linux. Trên máy dùng `riscv64-unknown-elf-gcc`, đặt `TOOLPREFIX=riscv64-unknown-elf-` trước lệnh.

```bash
python3 scripts/quang_demo.py live
```

**Khi cần chiếu ngay hoặc QEMU gặp lỗi.** Lệnh sau chỉ dùng Python 3. Nó đọc CSV và đối chiếu từng pha với log UART của **lượt 1, tuần 6**. Có thể chọn lượt 2–5 bằng `--repeat`. Hãy nói rõ với người xem khi đang mở log đã lưu.

```bash
python3 scripts/quang_demo.py replay
```

Để trình diễn trên chính máy Ubuntu của Quang, dùng `live`. Để mở [lượt tập ngày 05/12](../results/week07/quang-demo/README.md), dùng `python3 scripts/quang_demo.py replay --results results/week07/quang-demo`. Nếu build lỗi hoặc timeout, giữ thư mục log mà chương trình in ra. Sau đó có thể dùng lệnh `replay` trên để tiếp tục phần trình bày.

## Nhịp trình bày

| Thời điểm | Chiếu gì | Lời của Quang |
|---|---|---|
| 0:00–0:20 | Slide 1 | “Em là Đồng Xuân Quang. Em dùng cùng một bài đọc để trả lời hai câu hỏi. Bốn tiến trình đọc được bao nhiêu MiB mỗi giây? Khi chúng cùng vào cache, CPU phải thử lấy khóa bao nhiêu lần?” |
| 0:20–0:55 | Slide 2 | “Bốn tiến trình chờ cùng một tín hiệu, mỗi tiến trình đọc tệp riêng 16 KiB, lặp 64 lần. Mỗi mẫu phải so đúng toàn bộ 4 MiB và gặp EOF đúng vị trí. Bốn tệp chiếm 64 block trong khi cache chỉ có 30 buffer.” |
| 0:55–1:25 | Slide 3 | “Ở 3 CPU, trung vị năm lượt cold tăng từ 1,47 lên 2,11 MiB/s. Lượt warm tăng từ 1,71 lên 2,03. Đồng hồ host đo từ lúc gửi lệnh bắt đầu đến khi các tiến trình đã đọc, kiểm dữ liệu và kết thúc.” |
| 1:25–2:05 | Slide 4 | “Mỗi lần lấy được khóa tăng acquires một đơn vị. Mỗi lần test-and-set thấy khóa đang bận tăng failed một đơn vị. Nếu CPU thử hai lần bận rồi mới lấy được khóa thì bản đo ghi một acquire và hai lần failed.” |
| 2:05–2:45 | Slide 5 | “B0 dùng một khóa chung. Trên C0, ở 3 CPU nhóm bucket ghi nhiều lần thử lại nhất, kế đến là eviction. Khi tra cứu bị miss, C0 lấy eviction rồi giữ cả 13 khóa bucket để kiểm tra lại. Khóa đồng hồ LRU còn cập nhật tuổi khi buffer hết tham chiếu.” |
| 2:45–4:00 | Slide 6 rồi chuyển Terminal | “Em mở một lượt thật. Ở P01, mình nhìn số byte và MiB/s. Ở P04, mình nhìn hai cột acquires và failed theo loại khóa. Các con số đang chiếu thuộc một lần chạy. Biểu đồ vừa rồi dùng trung vị của năm lượt.” |

## Chỉ đúng dòng trên Terminal

1. Ở đầu cửa sổ, chỉ chế độ `LIVE` hoặc `REPLAY` và thư mục chứa log. Với live, tám lần boot, mỗi lần cold rồi warm, tạo 16 mẫu. Phần tóm tắt bên dưới hiển thị tám mẫu ở 3 CPU để so sánh trực tiếp.
2. Trong P01, chỉ `4,194,304 byte`. Ví dụ ở lượt 1 tuần 6, B0 cold mất 2,989 giây nên tốc độ là 4 MiB / 2,989 giây ≈ 1,34 MiB/s. Bảng trên slide tính trung vị đủ năm lượt.
3. Sang P04, chỉ nhóm `global` của B0 rồi `bucket`, `eviction` và `lru_clock` của C0. Ở mẫu C0 cold trên slide 6, failed bằng 506.036 + 164.280 + 24.492 = 694.808. Dòng `W6 LOCK global acquires=0 failed=0` trong raw log C0 là nhóm dành cho B0.
4. Nếu cần chứng minh trực tiếp, mở log sau từ thư mục gốc. Dòng `phase=cold` và `phase=warm` phân biệt hai pha. Mỗi pha có `W6 PASS bytes=4194304`.

```bash
less results/integration/week06-quang/bde8afc85922-C0-P04-cpus3-r01.log
```

Trong `less`, gõ `/phase=cold` rồi Enter để tìm lượt đầu. Bấm `q` để quay lại Terminal.

## Khi giảng viên hỏi

- **Vì sao warm vẫn có miss?** Warm là lần đọc thứ hai trên cùng máy ảo. Bốn tệp có tổng cộng 64 block dữ liệu, lớn hơn 30 buffer. Một số block đã bị thay ra trước lượt đọc tiếp theo.
- **Vì sao C0 có thể đọc nhanh hơn mà lại thử khóa nhiều hơn?** P01 đo thời gian đầu cuối trên kernel thường. P04 đếm vòng test-and-set trong bản dựng có gắn bộ đếm. Số vòng thử cho thấy CPU gặp khóa bận. Muốn quy đổi sang thời gian chờ hoặc xác định nguyên nhân tăng tốc cần có phép đo riêng.
- **Vì sao ở 1 CPU số failed bằng 0?** Khi lấy spinlock xv6 tắt ngắt trên hart hiện tại. Với một hart, không có hart khác tranh các khóa cache này cùng lúc. Tất cả 20 mẫu P04 chính thức ở 1 CPU vẫn có acquire.
- **Vì sao tổng trung vị khác tổng các trung vị?** Trong từng mẫu, tổng failed bằng tổng failed của các nhóm. Báo cáo cộng theo từng mẫu trước rồi lấy trung vị của năm tổng. Các trung vị theo nhóm có thể thuộc các lượt khác nhau.
- **Vì sao demo hôm nay có thể đổi thứ tự B0/C0?** Mỗi lần live chỉ lấy một mẫu cho mỗi tổ hợp và pha. Lượt tập 05/12 ghi 3,31 MiB/s cho B0 cold và 3,17 cho C0 cold. Kết luận của tuần 6 dùng năm lần boot ở mỗi tổ hợp. Thời gian theo đồng hồ host chịu ảnh hưởng lịch chạy của host/QEMU. Khối lượng 4 MiB và điều kiện PASS có thể kiểm lại ở cả hai buổi.
- **P04 có làm thay đổi thời gian chạy không?** Có thêm thao tác đếm. Ở C0, 3 CPU, trung vị thời gian P04 tuần 6 cao hơn P01 khoảng 21,9% ở cold và 33,2% ở warm. Chênh lệch quan sát còn gồm dao động lịch chạy.

## Nguồn để đối chiếu

- [Tổng hợp tuần 6](../results/integration/week06-quang/summary.md), [80 mẫu gốc](../results/integration/week06-quang/samples.csv) và [SHA, cấu hình, môi trường](../results/integration/week06-quang/environment.json).
- [Chương trình đọc đồng thời](../tests/week06/w6bench.c), [patch bộ đếm P04](../tests/week06/p04-locks.patch) và [mô tả phương pháp](../tests/week06/README.md).
- [Mã cache tại đúng SHA C0](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/bde8afc85922f103066e27c830fb75f0643d63cc/kernel/bio.c).
