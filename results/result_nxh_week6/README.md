# Nguyen Xuan Hai — Week 6

Thư mục lưu kết quả retest và minh chứng Week 6 của Nguyen Xuan Hai.

## Mục tiêu

- Retest D03, D04, D07 và D08 theo yêu cầu review.
- Đối chiếu R08 giữa C0 (read-ahead OFF) và C1 (read-ahead ON).
- Giữ nguyên cấu hình giữa C0/C1; chỉ thay đổi `READ_AHEAD_ENABLED`.
- Lưu raw log, metadata môi trường và ảnh chụp màn hình PASS.

## Trạng thái hiện tại

- D03/D04/D07/D08 và R08 đã có kết quả PASS trong bộ log Week 4, chạy trên source SHA `4364d308b665ea48ff07146033075302f5bbad4c`.
- Các kết quả đó **không được ghi nhận là đã chạy trên SHA mục tiêu** `bde8afc85922f103066e27c830fb75f0643d63cc`.
- Tại SHA `bde8afc`, D04/D07/D08 chưa có trong repository. Cần thống nhất với reviewer về SHA kiểm thử hoặc cách bổ sung test trước khi kết luận hoàn thành retest chính xác.
- Chưa thêm raw log hoặc ảnh mới vào thư mục Week 6. Chỉ bổ sung sau khi thực sự chạy và lưu được minh chứng.

## Metadata cần ghi cho mỗi lần chạy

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

## Minh chứng cần bổ sung

- [ ] C0 raw log và ảnh PASS.
- [ ] C1 raw log và ảnh PASS.
- [ ] D03 PASS.
- [ ] D04 PASS.
- [ ] D07 PASS.
- [ ] D08 PASS.
- [ ] R08 statistics for C0/C1.
- [ ] README cập nhật SHA và cấu hình thực tế.
 
**Nguyên tắc:** Không ghi PASS, số liệu hoặc provenance nếu chưa có log/ảnh xác minh tương ứng.
