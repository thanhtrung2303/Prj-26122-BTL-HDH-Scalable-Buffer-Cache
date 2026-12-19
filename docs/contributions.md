# Phân công và minh chứng đề tài 26122

## Thông tin cho ba trang đầu của báo cáo 15–20 trang

Ghi mã và tên đề tài, họ tên và MSSV theo danh sách nhận bài, bảng phân công, mức hoàn thành từng người, tỷ lệ đáp ứng yêu cầu kỹ thuật và địa chỉ GitHub công khai. Đối chiếu [bảng công việc của nhóm](https://trello.com/b/rMe3J4Uu/project-26122-buffer-cache-xv6) trước khi chốt tỷ lệ.

| Thành viên | MSSV | Công việc và minh chứng |
|---|---|---|
| Đồng Xuân Quang | 20233603 | Hash bucket, giữ chỗ theo slot, đo tranh chấp [#32](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/32) |
| Nguyễn Thành Trung | 20233680 | Timestamp LRU và thống kê [#31](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/31), tổng hợp benchmark [#34](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/34), tích hợp demo [#35](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/35) |
| Nguyễn Xuân Hải | 20233383 | Đọc trước theo cặp và kiểm thử dữ liệu [#33](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/33) |

Tỷ lệ 8/8 chỉ phản ánh các kịch bản demo. Đánh giá mức hoàn thành của mỗi thành viên và tỷ lệ đáp ứng kỹ thuật theo tiêu chí giảng viên và [bảng yêu cầu](requirements.md).

## Quá trình triển khai

| Thành viên | Các mốc trước V5 | Hồ sơ ban đầu |
|---|---|---|
| Đồng Xuân Quang | K01/K03 [#19](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/19), đo P01/P04 [#24](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/24), demo [#26](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/26) | [Tổ chức cache](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/cache-organization.md) · [Kiểm thử tuần 7](../results/week07/cpus4/quang/summary.md) |
| Nguyễn Thành Trung | Thống kê [#16](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/16), đo tuần tự [#22](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/22), tích hợp kiểm thử [#27](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/27), ma trận [#30](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/30) | [Ghi chú cache](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/buffer-cache-notes.md) · [Minh chứng tuần 3](../results/week03/trung/summary.md) |
| Nguyễn Xuân Hải | Kiểm thử đọc trước [#21](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/21), kiểm thử lại dữ liệu [#25](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/25) | [Đóng góp cá nhân](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/NguyenXuanHai202233383/README.md) · [Kiểm thử tuần 7](../results/week07/cpus4/hai/README.md) |

[Kế hoạch theo tuần](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/project-plan.md) ghi trách nhiệm, lịch bàn giao và quy trình đọc chéo. Khi đối chiếu công việc đã hoàn thành, xem PR, commit và log thực tế cùng [bảng Trello](https://trello.com/b/rMe3J4Uu/project-26122-buffer-cache-xv6).

## Dẫn chứng theo nội dung

| Nội dung | Nguồn đối chiếu |
|---|---|
| Thiết kế và đồng bộ | [Luồng truy cập V5](design/integration.md) · [Mã nguồn cache](../kernel/bio.c) |
| Biên dịch, khởi động và chạy | [1 CPU](../results/demo/demo-26122.log#L1-L161) · [4 CPU](../results/demo/demo-26122.log#L162-L326) |
| Kiểm thử tính đúng đắn | [Ma trận 21 mã](../tests/README.md#ma-trận-21-mã) và [kết quả demo](../results/demo/README.md) |
| Hiệu năng trên main | [Môi trường](../results/20261219-main-b70e46e/perf/manifest.json) · [Số liệu 10 mẫu](../results/20261219-main-b70e46e/README.md) |
| Hạn chế và đánh đổi | [So sánh B0, V4, V5](../results/20261219-main-b70e46e/perf/summary.md) · [Tài liệu tham khảo](references.md) |

Khi trích bảng, ghi rõ SHA `b70e46e`, số CPU, pha cache và đại lượng thống kê. Phân biệt số yêu cầu I/O với số block dữ liệu. Hai tính năng mở rộng chưa nghiệm thu là write-back flusher và cấu hình dung lượng cache khi boot.
