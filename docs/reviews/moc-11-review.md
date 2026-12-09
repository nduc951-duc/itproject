# Review mốc 11 — seed corpus RAG tiếng Việt

**Kết luận:** PASS WITH OPEN ITEMS, giới hạn ở seed corpus và provenance. Không nghiệm thu benchmark hay nghiên cứu cuối.

- Reviewer theo cấu hình gpt-6.1-sol/medium; không có BLOCKER/HIGH/MEDIUM/LOW cần sửa trong snapshot.
- HEAD: 41befe172e618d9aa1be68d8d530905a05e07c96.
- 13/13 input SHA-256 khớp trước/sau; canonical scope SHA-256 c4cb8b23e9deb3fcfbdfc64b24abdccb55121b4852a6cf18574e5b05f53a0106.
- License Apache-2.0, attribution và file LICENSE local khớp nguồn pin; pipeline khớp byte, recipe excerpt khớp lines 535–669; HOU giữ link-only theo phạm vi các trang quyền đã kiểm tra.
- Reading matrix có 20 hàng tính cả header, mỗi hàng 6 cột. Lỗi thiếu newline ở dòng nguồn cuối ban đầu đã sửa và ghi trong handoff.
- AC-D10 vẫn chưa tick; review không phải human approval hoặc nghiệm thu corpus. Không chạy test suite, retrieval, OCR hay benchmark.

## Việc còn mở

RV-01/RV-07/RV-08/RV-09 tiếp tục mở. Hai tài liệu cùng một upstream chưa đủ độ phủ, nhãn độc lập, nguồn scan/bảng/hình hay câu hỏi gold. Không dùng seed này để kết luận độ chính xác RAG tiếng Việt.

Scope snapshot: docs/reviews/moc-11-review-scope.json; handoff: docs/reviews/moc-11-handoff.md.
