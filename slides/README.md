# Kịch bản bảo vệ đề tài 26122

Chuẩn bị hai cửa sổ Terminal tại thư mục gốc của repo. Ở cửa sổ thứ nhất chạy `make demo CPUS=1`, ở cửa sổ thứ hai chạy `make demo CPUS=4`. Đợi cả hai vào shell xv6. Chạy từng phép thử lần lượt để tránh hai máy ảo cùng tạo tải khi đo.

| Bước | Lệnh hoặc tài liệu | Nội dung trình bày |
|---|---|---|
| 1 | [Thiết kế V5](../docs/design/integration.md) | Đưa 30 buffer vào 97 bucket. Chỉ ra cách giữ chỗ và tra lại trước khi công bố ánh xạ. |
| 2 | `cread` | Cho xem kết quả đọc chung, đọc riêng và 20 vòng kiểm thử. |
| 3 | `lru` | Đối chiếu K01 trên hai cấu hình. Giải thích K05–K07 và dòng LIVE PASS. |
| 4 | `perf` | Chỉ ra đơn vị MiB/s và số lần thử khóa thất bại. Trên 4 CPU, mở [bảng đối chứng](../results/20261219-main-b70e46e/perf/summary.md) để so B0 với V5. |
| 5 | `ra` | So sánh OFF/ON với cùng lượng dữ liệu. Giải thích vì sao một yêu cầu VirtIO có thể nạp hai block. |
| 6 | [Kết quả chính thức](../results/20261219-main-b70e46e/README.md) | Nêu kết quả 10 mẫu, giới hạn đo trên QEMU và trường hợp P01 cache ấm thấp hơn khi tăng số CPU. |

## Khi giảng viên hỏi về số liệu

- **Vì sao K01 bị bỏ qua?** Một hart không tạo được tình huống hai hart cùng trượt cache. Kiểm tra K01 ở cửa sổ 4 CPU.
- **Vì sao P04 bằng 0 trên 1 CPU?** Trong lần đo này cả B0 và V5 đều không ghi nhận lần thử khóa thất bại. Tỷ lệ giảm chỉ có ý nghĩa khi mẫu nền khác 0.
- **Vì sao số trên màn hình khác báo cáo?** Lượt demo chạy trực tiếp trong cùng phiên xv6. Phần `ARCHIVE ONLY` hiển thị trung vị. Bảng báo cáo dùng trung bình P01/P04 và trung vị thời gian P02.

Nếu cần xem lại kết quả đã ghi, mở [log theo từng kịch bản](../results/demo/README.md). Thoát mỗi cửa sổ QEMU bằng **Ctrl+A**, thả rồi nhấn **X**. [Kịch bản P01/P04 của Quang](quang-demo.md) lưu quy trình tuần 7.
