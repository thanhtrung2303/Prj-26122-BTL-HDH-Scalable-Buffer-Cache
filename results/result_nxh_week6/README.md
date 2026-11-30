# Nguyen Xuan Hai — Week 6

Thư mục theo dõi việc xử lý yêu cầu retest và lưu minh chứng Week 6 của Nguyen Xuan Hai.

## 1. Yêu cầu review cần xử lý

Review PR #21 ngày 2026-11-25 yêu cầu:
- Retest D03/D04/D07/D08 và R08 C0/C1 trên integration SHA `bde8afc85922f103066e27c830fb75f0643d63cc`, hoặc xác nhận lại SHA với nhóm.
- Giữ C0/C1 cùng source SHA, cùng workload và cùng cấu hình; chỉ đổi `READ_AHEAD_ENABLED`.
- Bổ sung ảnh/screenshot PASS cho D03, D04, D07, D08 và R08 C0/C1.

## 2. Đối chiếu source SHA

Đã kiểm tra trực tiếp nội dung Git:

| SHA | Nội dung đã xác minh |
|---|---|
| `bde8afc85922f103066e27c830fb75f0643d63cc` | Có `user/d03test.c` và `cache_stat`; không có `user/d04test.c`, `user/d07test.c`, `user/d08test.c`. |
| `4364d308b665ea48ff07146033075302f5bbad4c` | Có đủ D03/D04/D07/D08; README và raw logs Week 4 hiện tại ghi nhận bộ test/R08 đã chạy trên SHA này. |

Lưu ý quan trọng:
- `4364d30` và `bde8afc` **không nằm trên cùng một chuỗi commit tuyến tính**. Git compare báo `diverged`, merge base `5676cf4bb4b67523aff2e7d0ad3cb9f000166444`; do đó không được xem hai SHA là tương đương.
- Review ngày 2026-11-25 nhắc đến log cũ có SHA `dbfe498...`. Bộ README/log Week 4 được cập nhật sau đó hiện ghi SHA `4364d308...`. Hai mốc này phải được phân biệt; không sửa nội dung log cũ để đổi provenance.
- Không thể tuyên bố D04/D07/D08 đã chạy trên chính `bde8afc`, vì các chương trình test đó không tồn tại trong tree của SHA này.

## 3. Quyết định cần reviewer/nhóm xác nhận

Có hai cách hợp lệ, cần thống nhất trước khi chạy lại:
1. Chọn một integration SHA mới có đủ D03/D04/D07/D08 và xác nhận SHA đó là target chính thức; sau đó chạy C0/C1 trên cùng SHA.
2. Giữ `bde8afc` làm base, bổ sung D04/D07/D08 và các thay đổi cần thiết vào một commit descendant, rồi chạy test trên SHA descendant mới. Kết quả khi đó phải được ghi bằng SHA descendant, **không** được ghi là `bde8afc`.

Không thể vừa chạy D04/D07/D08 (chưa tồn tại ở `bde8afc`) vừa tuyên bố tested SHA chính xác là `bde8afc`.

## 4. Trạng thái Week 6

- [x] Kiểm tra nội dung tree của SHA `bde8afc`.
- [x] Kiểm tra tree có đủ bốn chương trình test tại SHA `4364d30`.
- [x] Xác minh README/raw logs Week 4 hiện tại ghi provenance `4364d30`.
- [x] Có một ảnh chụp terminal `Screenshot_20261129_144644.png`; ảnh hiển thị test output và `SOURCE_SHA=4364d30...`, không phải retest trên target `bde8afc`.
- [ ] Nhận xác nhận target SHA từ reviewer/nhóm.
- [ ] Chạy D03/D04/D07/D08 trên target SHA đã thống nhất.
- [ ] Chạy R08 C0 và C1 trên cùng SHA, cùng workload/config (chỉ khác `READ_AHEAD_ENABLED`).
- [ ] Lưu raw logs C0/C1 và từng test của lần retest.
- [ ] Lưu screenshot PASS cho target SHA đã thống nhất.
- [ ] Cập nhật bảng kết quả, metadata và kết luận sau khi có log thật.

## 5. Metadata cho lần retest

- Tested source SHA:
- Branch:
- CPU / RAM QEMU:
- `READ_AHEAD_ENABLED`:
- `READ_AHEAD_BLOCKS`:
- `BCACHE_SELFTEST`:
- `BCACHE_K01`:
- Host OS / compiler / QEMU version:
- Build command:
- Test commands:
- Result:

**Trạng thái hiện tại: BLOCKED — chờ xác nhận target SHA.** Ảnh hiện có là bằng chứng của lần chạy trên `4364d30`, không phải bằng chứng retest Week 6 trên SHA mục tiêu. Chưa có raw logs hoặc screenshot retest mới trên target SHA; vì vậy không đánh dấu các bài test là PASS trong Week 6. Kết quả Week 4 chỉ là bằng chứng lịch sử, không thay thế retest theo yêu cầu review.
