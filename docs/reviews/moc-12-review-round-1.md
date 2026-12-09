# Review mốc 12 — vòng 1

**Kết luận:** PASS WITH OPEN ITEMS cho corpus học tập, không phải benchmark.

## Findings LOW

1. Attribution LangChain4j ghi sai commit và trỏ sai tên file license so với manifest. Finding liên quan AC-D10/RV-09.
2. Mô tả scope digest không chỉ rõ canonicalization/sắp xếp. Các input hashes không đổi; cần ghi rõ rule. Finding liên quan snapshot process/RV-02.
3. Metadata/attribution/report chưa ghi rõ cả hai tài liệu Microsoft có disclaimer Co-op Translator dịch AI. Finding liên quan AC-D11/RV-10.
4. Report nói manifest chứa file byte length nhưng schema chỉ có SHA-256. Cần sửa claim hoặc thêm trường. Finding liên quan AC-D10.

Reviewer xác nhận: HEAD và 24/24 input hashes khớp, handoff hash khớp; 6/6 corpus + 3/3 license checksums khớp; CSV 24 dòng/6 cột; no test, OCR, ingestion, retrieval or benchmark. AC-D10/D11 và RV-09/RV-10 còn mở; người thật vẫn cần duyệt nội dung.
