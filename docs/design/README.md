# Thiết kế kỹ thuật V5 · Đề tài 26122

[So sánh với xv6 gốc](../design.md) · [Yêu cầu R01–R06](../requirements.md) · [Đóng góp và PR](../contributions.md)

Bản đo [b70e46e](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/b70e46eacad3eb36f786e135daf056d8bf0f0c92) dùng 30 buffer, 97 bucket và cửa sổ đọc trước tối đa hai block. Số bucket quyết định cách phân tán khóa. Số buffer quyết định lượng dữ liệu cache có thể giữ.

| Câu hỏi | Tài liệu | Phụ trách | Kiểm chứng |
|---|---|---|---|
| Một lần đọc đi qua những lớp nào? | [Tích hợp và thứ tự khóa](integration.md) | Nguyễn Thành Trung tổng hợp | D03, D04, D07, D08 |
| Hai CPU cùng trượt cache thì ai cấp buffer? | [Hash bucket và giữ chỗ](hash-bucket.md) | Đồng Xuân Quang | K01, K03, P01, P04 |
| Khi nào một buffer được tái sử dụng? | [Timestamp LRU](timestamp_lru.md) | Nguyễn Thành Trung | K05, K06, K07 |
| Kernel phân biệt hit, miss và I/O thế nào? | [Thống kê cache](cache_statistics.md) | Nguyễn Thành Trung | S02, K09, snapshot/reset |
| Khi nào hai block được đọc bằng một yêu cầu? | [Đọc trước tuần tự](read-ahead.md) | Nguyễn Xuân Hải | R08, K09, P02 |

## Cách đối chiếu với chương trình

- [Mã nguồn cache](../../kernel/bio.c) chứa đường tra cứu, thay thế và thống kê. [Cấu hình](../../kernel/param.h) quy định kích thước cache và cửa sổ đọc trước.
- [Ma trận 21 mã](../../tests/README.md#ma-trận-21-mã) ghi tiêu chí theo từng ca. [Hướng dẫn demo](../../demo/README.md) mô tả cách chạy trên 1 và 4 CPU.
- [Bộ đo chính thức](../../results/20261219-main-b70e46e/README.md) dùng 10 mẫu mỗi điểm. [Log demo](../../results/demo/README.md) ghi riêng bốn kịch bản trên từng cấu hình.
- [Hồ sơ ban đầu](../references.md#hồ-sơ-trước-khi-hợp-nhất) lưu các phương án cũ để đối chiếu quá trình phát triển.
