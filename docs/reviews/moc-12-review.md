# Review mốc 12 — mở rộng corpus RAG tiếng Việt

**Kết luận cuối:** PASS WITH OPEN ITEMS sau 2 vòng review, chỉ trong phạm vi corpus học tập và provenance. Không nghiệm thu corpus đại diện, gold evidence hoặc benchmark.

## Vòng 1

Reviewer gpt-6.1-sol/medium ghi nhận 4 finding LOW: (1) attribution LangChain4j sai commit/license path; (2) canonical scope digest thiếu quy tắc sắp xếp; (3) thiếu ghi chú rằng cả hai lesson Microsoft có disclaimer dịch AI; (4) report tuyên bố manifest lưu byte length dù schema không có trường này.

## Sửa và xác nhận vòng 2

- Attribution LangChain4j thống nhất commit `a97b14740f563bc0453a471a2578ec10cabd8904` và license snapshot riêng `LICENSE-MIT-LANGCHAIN4J.txt`.
- Quy tắc digest ở scope vòng 1 ghi rõ dùng input_files theo thứ tự danh sách, UTF-8, TAB, LF, SHA-256 chữ thường và một LF cuối; tính lại trùng digest `6c64bff9116e358fca839acbc159d7da430545685f5aae9304843662af44f057`.
- README, manifest, attribution và report cho biết cả hai bài Microsoft có disclaimer Co-op Translator về dịch AI.
- Report không còn nói manifest lưu byte length.

Reviewer xác nhận không có finding kỹ thuật mới. Snapshot vòng 2 có 27/27 input hash, handoff hash và HEAD khớp; 6/6 tài liệu corpus và 3/3 license snapshot khớp manifest; Git blob IDs giữ nguyên. Scope vòng 2: `docs/reviews/moc-12-review-fix-scope.json`; handoff: `docs/reviews/moc-12-review-fix-handoff.md`; digest: `ef9c8ce129aabd8466d5172c31613975e08c15839ea92b698169ba1abc74486d`.

## Open items

- AC-D10/AC-D11 chưa tick; reviewer không thay thế người duyệt/giảng viên.
- RV-09/RV-10 còn mở; RV-08 không được giải quyết.
- Cần người thật rà hai bản dịch và hai summary; đọc sâu toàn văn/phương pháp; kiểm tra license riêng ViCH-QA; tạo câu hỏi/gold evidence và protocol được duyệt trước khi benchmark.
- Không chạy test suite, OCR, ingestion, retrieval hoặc benchmark trong mốc này.
