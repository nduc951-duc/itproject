# Audit mở rộng corpus RAG tiếng Việt v2

**Ngày:** 17/11/2026  
**Trạng thái:** PASS WITH OPEN ITEMS qua 2 vòng review. Chưa phải benchmark.  
**Phạm vi:** chọn nguồn, kiểm tra license/provenance, snapshot/tóm lược có kiểm soát; không sửa UI, không tạo QA gold, không chạy retrieval/OCR.

## 1. Kết luận phạm vi

Corpus v2 là phiên bản additive; hai tài liệu Nôm-VN trong v1 được kế thừa không chỉnh sửa. v2 có tổng 6 tài liệu ingest: 2 tài liệu Nôm, 2 bài học tiếng Việt Microsoft, 2 bản tóm lược AI-assisted do dự án soạn từ bài nghiên cứu CTU và Acadlore. Có 4 tổ chức/nhóm xuất bản nguồn được nhận diện. Đây là bước mở rộng nguồn học tập, chưa đủ để gọi là corpus đại diện hay benchmark tiếng Việt.

Tài liệu nguồn nguyên văn chỉ được snapshot khi license và revision đủ rõ. Bài học Microsoft được ghim commit, license MIT và lưu per-repository license snapshots. Hai bài nghiên cứu được nêu license CC BY-NC 4.0 / CC BY 4.0; corpus chỉ chứa summary mới bằng tiếng Việt, không chứa toàn văn. Các summary này còn là draft AI-assisted và cần người duyệt.

## 2. Danh mục và quyết định

| Nguồn | Nội dung/đóng góp | Quyền và revision | Quyết định / giới hạn |
|---|---|---|---|
| Nôm-VN | Pipeline trích xuất và recipes retrieval/RAG | Apache-2.0, commit 2c99458ff55d7aa6b8c97398e2f0b1282efbcb73; v1 đã có source blob + SHA-256 | Kế thừa nguyên trạng; không tính là nguồn mới ở v2. |
| Microsoft Generative AI for Beginners | Bài học tiếng Việt về RAG/vector DB, chunking, embedding, keyword/vector/hybrid retrieval và ứng dụng ví dụ | MIT; commit c9657f3fdb6e4f50a168b1d026eadf4cda2f0d07; source Git blob 09e022d188d80132ed1cccfa9af36fcafa870554 khớp snapshot | Snapshot nguyên văn Markdown, license đi kèm. Có disclaimer dịch AI; ví dụ và tên dịch vụ mang tính thời điểm; không phải tài liệu trung lập. Ảnh/video link không được sao chép/audit. |
| Microsoft LangChain4j for Beginners | Bài thực hành RAG đi qua xử lý tài liệu, chunking, embedding, semantic search, answer generation và reranking | MIT; commit a97b14740f563bc0453a471a2578ec10cabd8904; source Git blob ad36005ae5f7b01fb49c4de82d800de7e57d7121 khớp snapshot | Snapshot nguyên văn; nội dung gắn với LangChain4j, demo in-memory và app cụ thể. Bản dịch có disclaimer Co-op Translator; chưa human-review. |
| CTU Journal — ViChat/SACR | Ví dụ nghiên cứu về giữ ngữ cảnh chunk, benchmark ViCH-QA và trade-off giữa NDCG@10/Hit@10 | DOI 10.22144/ctujoisd.2026.056; bài báo ghi CC BY-NC 4.0; trang bài/abstract kiểm tra 17/11/2026 | Chỉ tạo summary mới bằng tiếng Việt từ metadata/abstract; không sao chép bài hoặc dataset. Số liệu là author-reported, chưa đọc toàn văn/tái lập. |
| Acadlore JORIT — offline RAG | Ví dụ ứng dụng RAG ngoại tuyến trên văn bản pháp luật an toàn thực phẩm Việt Nam; nêu Chroma/Qwen/bge-small-en | DOI 10.56578/jorit050108; trang bài nêu CC BY 4.0 | Chỉ tạo summary tiếng Việt từ trang đầu/abstract; chưa audit chi tiết metric, nhãn, độ bất định hay khả năng tái lập. |
| ViHERMES | Candidate benchmark QA đa bước trên quy định y tế Việt Nam | CC BY-NC-SA 4.0; dataset gated, yêu cầu đăng nhập/form và điều kiện trích dẫn | Link-only; không gửi form, không tải hay ingest. Cần xác minh quyền truy cập, điều kiện sử dụng và nguồn văn bản trước khi cân nhắc. |
| HOU chatbot RAG | Bài báo tiếng Việt về chatbot hỏi đáp tài liệu kỹ thuật | DOI 10.59266/houjs.2026.1173; license tái phân phối chưa thấy rõ trên trang đã kiểm tra | Link-only; không copy PDF/toàn văn. |
| ViCH-QA | Benchmark được bài CTU nhắc tới | License/access riêng của dataset chưa xác minh | Link-only; không lấy article license làm bằng chứng dataset cũng cùng license. |

## 3. Artifact và provenance

- Corpus README: data/corpus/rag-vietnamese-v2/README.md.
- Attribution và license notes: data/corpus/rag-vietnamese-v2/ATTRIBUTION.md; mỗi repo Microsoft có file MIT riêng.
- Manifest per-document: data/manifests/rag-vietnamese-v2.json.
- Hai snapshot Microsoft khớp GitHub blob IDs tại commit đã ghim; hash SHA-256 từng file nằm trong manifest.
- Summary CTU/JORIT khai rõ là AI-assisted project-authored draft, phạm vi nguồn chỉ metadata/abstract hoặc trang đầu/abstract, chưa human review.
- Không copy PDF, ảnh/video, ViHERMES/ViCH-QA hoặc bất kỳ dữ liệu gated nào.

## 4. Đánh giá chất lượng và độ phù hợp

### Điểm tốt

- Có provenance, license, revision/DOI, source blob (với Git snapshot), transformation, checksum và trạng thái dịch/summary.
- Có thêm nội dung về các pha RAG ngoài seed ban đầu; nguồn loại tutorial được phân biệt với bài nghiên cứu.
- Không biến số liệu paper thành kết quả của đề tài; dataset có quyền chưa rõ được loại khỏi ingest.

### Điểm yếu/rủi ro

1. Cả hai bài học Microsoft có disclaimer Co-op Translator về dịch AI; thuật ngữ như embedding, vector database, reranker và diễn giải RAG cần người có chuyên môn rà.
2. Hai summary nghiên cứu được dựng từ abstract/metadata, không thể thay thế đọc phương pháp/kết quả đầy đủ. Draft chưa được người dùng/giảng viên phê duyệt.
3. Hai tutorial cùng Microsoft nên corpus vẫn tập trung; 4 tổ chức gồm cả publisher của bài báo và nhóm dự án chứ chưa đồng nghĩa 4 miền nội dung độc lập.
4. Bài JORIT nêu BAAI/bge-small-en-v1.5 cho câu hỏi tiếng Việt. Đây là điểm cần benchmark cẩn thận; tên model không đủ kết luận model kém.
5. Nguồn CTU có số liệu mới và dataset QA nhưng bộ dữ liệu không được ingest, chưa audit license truy cập ViCH-QA hay tái lập claim.
6. Không có gold questions/evidence, split chống leakage, đánh giá parser/chunker, hay kết quả recall/reranking/generation.
7. Không có PDF/scan/bảng/hình trong corpus v2; đây không giải quyết rủi ro chuyển đổi/OCR RV-08.

## 5. Acceptance criteria và rủi ro

- AC-D10: **chưa tick**. Nguồn v2 có provenance khá rõ nhưng cần Reviewer và người thật xác nhận attribution, source/asset scope, ngữ cảnh tài liệu trước khi công nhận đủ.
- AC-D11: mới thêm, **chưa tick**. Cần người thật duyệt translation/summary và đủ nguồn độc lập trước khi tuyên bố độ đa dạng đạt.
- RV-09: còn mở nhưng giảm một phần: 6 tài liệu/4 tổ chức, vẫn chưa có gold QA hay tính đại diện.
- RV-10: còn mở: chất lượng bản dịch và hai summary AI-assisted chưa human-reviewed.
- RV-08: không đổi; corpus này không có PDF/OCR.
- RV-07: không đóng; tài liệu này chưa thay thế phần học sâu từng giai đoạn.

## 6. Bằng chứng kiểm tra kỹ thuật

- GitHub source blob SHA của hai file Microsoft khớp lần lượt 09e022d188d80132ed1cccfa9af36fcafa870554 và ad36005ae5f7b01fb49c4de82d800de7e57d7121.
- Manifest đã parse được; SHA-256 của 6 tài liệu corpus và 3 license snapshot khớp; git diff --check sạch.
- Chưa chạy bộ test, converter, OCR, ingestion, retrieval, API có phí hay benchmark.

## 7. Bước tiếp theo

M12 review đã hoàn tất. Tiếp theo cần người thật rà thuật ngữ/bản dịch và hai summary; đọc toàn văn phương pháp của hai nghiên cứu, đối chiếu số liệu; kiểm tra license riêng của ViCH-QA nếu định dùng. Chỉ sau khi người hướng dẫn duyệt corpus/phạm vi mới tạo bộ QA có gold evidence và protocol so sánh.
## 8. Kết quả Reviewer

Reviewer gpt-6.1-sol/medium kết luận PASS WITH OPEN ITEMS sau 2 vòng. Vòng 1 có 4 finding LOW về attribution commit/license, quy tắc digest, disclaimer dịch AI và claim byte length; Dev đã sửa cả bốn. Vòng 2 không ghi nhận finding mới; 27/27 input hash và handoff khớp, 6/6 corpus files + 3/3 license hashes khớp manifest. Xem docs/reviews/moc-12-review.md.

Kết luận chỉ áp dụng cho snapshot/provenance corpus học tập. Reviewer không đóng AC-D10/D11 hay RV-09/RV-10, không xác nhận chất lượng bản dịch/summary thay người thật, và không nghiệm thu benchmark.
