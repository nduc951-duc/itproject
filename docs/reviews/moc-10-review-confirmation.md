# Xác nhận review lượt 2 — mốc 10

**Kết luận Reviewer:** `PASS WITH OPEN ITEMS` trong phạm vi xác nhận finding Low; không nghiệm thu OCR/gold/benchmark.

- Reviewer xác nhận finding nội dung ở Bài 07 đã xử lý: đầu/kết luận phân biệt rõ M09 lý thuyết/protocol và M10 audit/sample; chưa có converter tích hợp, text gold được duyệt, OCR, CER/WER, benchmark hoặc downstream retrieval.
- **21/21 SHA-256 input khớp trước/sau**, HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`.
- AC-P01..P07 chưa tick. RV-01/02/03/05/07/08 tiếp tục mở; RV-08 chỉ giảm cho hai trang.
- Reviewer ghi nhận hai LOW metadata trong snapshot/handoff: handoff ghi `20/20` thay vì `21/21`; trường `scope_sha256` `112f2e09...` không tái lập được theo canonical algorithm.
- **Chuẩn hóa sau review:** scope gồm 21 leaf hashes; SHA-256 canonical được tính bằng cách sắp ordinal các chuỗi `path + ' ' + sha256`, nối bằng LF, không có LF cuối, rồi SHA-256 UTF-8: `d0c96bd84fe371444e4a36053790f2e99970c0104b30fccdc5c32ed0d1b19d99`. Kết quả được tính lại từ 21 inputs trong `moc-10-confirmation-scope.json` bằng Python stdlib. Snapshot gốc được giữ nguyên làm lịch sử; giá trị canonical này chưa được Reviewer xác minh lại sau tính toán.
- Handoff ban đầu cũng được giữ nguyên như bản đã review; lấy **21/21** ở artifact xác nhận này làm số lượng chính xác.

Artifacts: [review lượt 1](moc-10-review.md), [scope review ban đầu](moc-10-review-scope.json), [handoff xác nhận gốc](moc-10-confirmation-handoff.md), [scope xác nhận gốc](moc-10-confirmation-scope.json).
