# Nguồn tham khảo

- Mã nguồn: https://github.com/mit-pdos/xv6-riscv
- Tài liệu môn xv6 MIT: https://pdos.csail.mit.edu/6.1810/
- Project catalogue: mục 26122 do giảng viên cung cấp.
- Tutorial4_Xv6.pdf: cài đặt, build/chạy xv6 và thực hành syscall.
- Progress Report template.docx: cấu trúc báo cáo chính thức.
- [25224] Progress Report sample week1.docx: tham khảo cách trình bày; không sao chép kết quả của nhóm mẫu.

## Hồ sơ trước khi hợp nhất

Các đường dẫn dưới đây cố định tại [commit 701b86b](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/tree/701b86b03096226454f766b4e92ae5a75443e33d). Nhóm giữ bản gốc để đối chiếu lịch sử thiết kế, đóng góp của từng thành viên và các hướng dẫn của từng tuần. Xem [tổng quan](design.md) và [các tài liệu thiết kế V5](design/README.md) để đối chiếu bản đã tích hợp.

| Nhóm | Tài liệu gốc |
|---|---|
| Khảo sát và cài đặt | [Môi trường](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/setup.md) · [Tổ chức cache](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/cache-organization.md) · [Ghi chú](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/buffer-cache-notes.md) |
| Thiết kế | [Mục lục](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/README.md) · [Bucket](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/hash-bucket.md) · [LRU](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/timestamp_lru.md) · [Thống kê](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/cache_statistics.md) · [Đọc trước](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/read-ahead.md) · [Tích hợp](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/integration.md) |
| Hồ sơ của Hải | [Phân công](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/NguyenXuanHai202233383/README.md) · [Phân tích](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/NguyenXuanHai202233383/buffer-cache-analysis.md) · [Kiểm thử](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/NguyenXuanHai202233383/testing-plan.md) |
| Tổ chức và báo cáo | [Kế hoạch](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/project-plan.md) · [Nguồn cho báo cáo](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/reports/final/README.md) |
| Kiểm thử | [Ma trận](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/tests/test_plan.md) · [Quy trình tuần 6](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/tests/week06/README.md) · [Script](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/scripts/README.md) |
| Bảo vệ | [Kịch bản nhóm](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/slides/README.md) · [Kịch bản P01/P04](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/slides/quang-demo.md) |
