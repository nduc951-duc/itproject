# Mốc 17 — Reviewer xác nhận vòng 2

**Verdict: PASS WITH OPEN ITEMS — design accepted; Task 1 may proceed.** Không còn finding trong phạm vi confirmation.

- HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`; 17/17 SHA-256 khớp trước/sau.
- Đã xử lý hai finding MEDIUM vòng 1: từ chối newline forms không hỗ trợ trước parse; validation/project nhận block/source extents và chặn endpoint vượt bounds.
- Schema-v2 anchor chỉ được gắn implicit `decoded_text_codepoint_v1` sau kiểm tra checksum và exact UTF-8-SIG decoded slice.
- Không sửa code, không chạy tests, không duyệt nhãn và không chạy benchmark. AC-C01/AC-P02/AC-M03 chưa đạt; RV-03/RV-05 vẫn mở chờ implementation/evidence.

Vòng 1: [review](moc-17-review-round-1.md). Confirmation scope: [handoff](moc-17-confirmation-handoff.md), [manifest](moc-17-confirmation-scope.json).
