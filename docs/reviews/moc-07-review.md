# Review mốc 07 — lượt 1

- Ngày: 2026-11-15
- Reviewer: `gpt-6.1-sol`, reasoning `medium` (model được chỉ định trực tiếp khi gọi reviewer).
- Kết luận: **PASS WITH OPEN ITEMS** cho thiết kế workflow; chưa xác nhận config đã được nạp trong phiên Codex của người dùng.
- Phạm vi: đọc tĩnh tiến độ, tiêu chí, sổ rủi ro, cấu hình và quy trình hiện có; không chạy benchmark/test, không duyệt nhãn, không sửa file.

## Findings

1. **MEDIUM — Config giới hạn child agent không khóa primary thread.** Đã sửa mô tả: giới hạn một child agent chỉ là cap; tính tuần tự phụ thuộc quy trình handoff và đóng băng repo.
2. **LOW — Handoff không định danh snapshot, nhất là file untracked.** Đang thêm HEAD cùng SHA-256 file đầu vào trong `moc-07-review-scope.json`.
3. **LOW — G4 ghi lý do lỗi thời “chưa có checkpoint”.** Đã cập nhật: checkpoint/archive/replay đã có; G4 vẫn chưa đạt do clean setup, completion/recovery và phần giải thích sâu còn thiếu.

## Xác minh reviewer

- Xác nhận cấu hình model chính và hai custom agent có đúng model/reasoning yêu cầu.
- Cấu trúc `.codex/config.toml` và standalone `.codex/agents/*.toml` được reviewer đối chiếu với tài liệu Codex hiện tại.
- Reviewer không sửa file. Quyền công cụ kế thừa từ phiên cha; câu “không sửa” là chỉ dẫn, không phải sandbox độc lập.
- Quy trình không tick AC, không chuyển draft thành approved, không tuyên bố nghiên cứu đã nghiệm thu.

## Giới hạn kết luận

Chưa kiểm tra project trust/reload hoặc chứng minh client của người dùng đã nạp cấu hình. Cần xem model thực tế khi mở phiên mới tại repo. Nguồn trạng thái của các finding đã xử lý nằm ở handoff và review scope của lượt xác nhận.