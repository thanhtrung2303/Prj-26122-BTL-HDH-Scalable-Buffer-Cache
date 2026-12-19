# Nguồn minh chứng cho báo cáo cuối kỳ

**Đề tài 26122 · Scalable Buffer Cache with Read-ahead**

[Mã nguồn](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache) · [Bản tích hợp demo](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/afa46a028c656d6b982232378d00bcea76d43bba) · [Cách chạy](../../demo/README.md)

## Ba trang đầu của báo cáo 15–20 trang

Ghi mã và tên đề tài, họ tên và MSSV theo danh sách nhận bài, bảng phân công, mức hoàn thành từng người, tỷ lệ đáp ứng yêu cầu kỹ thuật và địa chỉ GitHub công khai. Đối chiếu [bảng công việc của nhóm](https://trello.com/b/rMe3J4Uu/project-26122-buffer-cache-xv6) trước khi chốt tỷ lệ.

| Thành viên | MSSV | Công việc và minh chứng |
|---|---|---|
| Đồng Xuân Quang | 20233603 | Hash bucket, giữ chỗ theo slot, đo tranh chấp [#32](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/32) |
| Nguyễn Thành Trung | 20233680 | Timestamp LRU và thống kê [#31](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/31), tổng hợp benchmark [#34](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/34), tích hợp demo [#35](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/35) |
| Nguyễn Xuân Hải | 20233383 | Đọc trước theo cặp và kiểm thử dữ liệu [#33](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/33) |

Tỷ lệ 8/8 chỉ phản ánh các kịch bản demo. Đánh giá mức hoàn thành của mỗi thành viên và tỷ lệ đáp ứng kỹ thuật theo tiêu chí giảng viên và [bảng yêu cầu](../../docs/requirements.md).

## Dẫn chứng theo nội dung

| Nội dung | Nguồn đối chiếu |
|---|---|
| Thiết kế và đồng bộ | [Luồng truy cập V5](../../docs/design/integration.md) · [Mã nguồn cache](../../kernel/bio.c) |
| Biên dịch, khởi động và chạy | [1 CPU](../../results/demo/demo-26122.log#L1-L161) · [4 CPU](../../results/demo/demo-26122.log#L162-L326) |
| Kiểm thử tính đúng đắn | [Ma trận 21 mã](../../tests/test_plan.md#9-lưu-minh-chứng) và [kết quả demo](../../results/demo/README.md) |
| Hiệu năng trên main | [Môi trường](../../results/20261219-main-b70e46e/perf/manifest.json) · [Số liệu 10 mẫu](../../results/20261219-main-b70e46e/README.md) |
| Hạn chế và đánh đổi | [So sánh B0, V4, V5](../../results/20261219-main-b70e46e/perf/summary.md) · [Tài liệu tham khảo](../../docs/references.md) |

Khi trích bảng, ghi rõ SHA `b70e46e`, số CPU, pha cache và đại lượng thống kê. Phân biệt số yêu cầu I/O với số block dữ liệu. Hai tính năng mở rộng chưa nghiệm thu là write-back flusher và cấu hình dung lượng cache khi boot.
