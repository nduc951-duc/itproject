# Corpus RAG tiếng Việt — seed v1

**Trạng thái:** seed để học và thử pipeline; chưa phải bộ đánh giá/benchmark.

## Nội dung hiện có

| Tài liệu | Nội dung | Nguồn |
| --- | --- | --- |
| 01-document-extraction-pipeline.md | Pipeline nạp và trích xuất tài liệu, OCR, chuẩn hóa, kiểm tra schema | Nôm-VN docs/pipeline.md, snapshot giữ nguyên |
| 02-rag-retrieval-recipes-excerpt.md | Ví dụ retrieval dense/BM25/hybrid, RRF, reranking và RAG | Trích đoạn Nôm-VN docs/recipes.md, dòng 535–669, giữ nguyên |

Cả hai tài liệu hiện đến từ cùng một dự án. Bộ này hữu ích để thử cách nạp tài liệu Markdown và truy hồi khái niệm RAG tiếng Việt, nhưng chưa đại diện cho nhiều tác giả, miền, kiểu tài liệu hay quan điểm.

## Quyền và provenance

Nguồn Nôm-VN được ghim tại commit 2c99458ff55d7aa6b8c97398e2f0b1282efbcb73. Repository khai báo Apache License 2.0. Bản giấy phép được giữ tại LICENSE-NOM-APACHE-2.0.txt; ghi công và phạm vi trích đoạn ở ATTRIBUTION.md. Checksum từng artifact nằm trong ../../manifests/rag-vietnamese-v1.json.

Bài báo tiếng Việt của HOU về chatbot RAG được ghi trong manifest dưới dạng **link-only**. Không tải/copy bài báo vì các trang quyền sử dụng đã kiểm tra chưa cho thấy giấy phép mở rõ ràng.

## Giới hạn sử dụng

- Corpus chưa có nhãn câu hỏi/đáp án/bằng chứng, chưa có human review và không dùng để tính điểm retrieval.
- Số benchmark, so sánh model và khuyến nghị trong tài liệu upstream là tuyên bố của tác giả nguồn; chưa được tái lập độc lập trên corpus này. Không trích chúng như kết quả của đề tài.
- Chưa audit tài liệu nguồn ngoài hai Markdown đã chọn, nội dung trích dẫn bên trong, hoặc license riêng của model/dataset/thư viện được nhắc tới.
- Không đại diện cho tài liệu PDF, scan, bảng, ảnh hoặc các miền tiếng Việt khác.

Mở báo cáo audit tại report/03-corpus-rag-tieng-viet.md.
