# Audit seed corpus RAG tiếng Việt

**Cập nhật:** 17/11/2026  
**Phiên bản:** rag-vietnamese-v1  
**Review:** PASS WITH OPEN ITEMS ngày 17/11/2026 trong phạm vi seed/provenance; chưa phải corpus đánh giá.

## Mục tiêu

Tạo một nguồn tiếng Việt thực tế về RAG để học luồng ingest/retrieval và làm dữ liệu thử ban đầu cho console project. Không mở rộng UI và không tuyên bố đây là một hệ thống hoàn chỉnh hay một benchmark.

## Nguồn đã chọn

### Nôm-VN — được sao chép theo giấy phép upstream

Repository Nôm-VN cung cấp tài liệu tiếng Việt về xử lý tài liệu và cách cấu hình retrieval/RAG. Tại commit 2c99458ff55d7aa6b8c97398e2f0b1282efbcb73, file LICENSE là Apache 2.0. Corpus giữ nguyên docs/pipeline.md và trích đoạn retrieval/RAG ở dòng 535–669 từ docs/recipes.md; license đầy đủ và ghi công đi kèm. Source blob SHA-1 và checksum SHA-256 của các file trong corpus được lưu trong manifest.

Các tài liệu này phù hợp làm tư liệu thử ingest Markdown: pipeline có bảng và sơ đồ Mermaid; recipe có mã Python, thuật ngữ tiếng Việt/Anh, tên model và số liệu. Đây là kiểm tra cấu trúc nội dung, không phải đánh giá chất lượng parser/chunker hay RAG.

**Cảnh báo bằng chứng:** các kết quả benchmark và khuyến nghị trong upstream là claim của chính dự án Nôm. Đề tài chưa đọc/đánh giá độc lập toàn bộ methodology, dữ liệu, license của dataset/model, cũng chưa tái lập số đo. Không đưa những con số đó vào bảng kết quả của đề tài như dữ liệu đã xác nhận.

### Bài báo HOU — chỉ giữ metadata và liên kết

Đã ghi nhận bài “Xây dựng hệ thống chatbot hỏi đáp trên tài liệu kỹ thuật sử dụng Retrieval-Augmented Generation”, DOI 10.59266/houjs.2026.1173, trang bài báo https://jshou.edu.vn/houjs/article/view/1173. Trang bài báo mô tả pipeline hai pha và thí nghiệm retrieval/reranking, nên phù hợp làm tài liệu đọc cho báo cáo.

Tại ngày audit, trang bài báo và trang gửi bài đã kiểm tra không nêu giấy phép mở tái phân phối rõ ràng. Vì vậy không lưu PDF/văn bản bài báo vào corpus; chỉ ghi link trong manifest và reading matrix. Đây không phải kết luận pháp lý về toàn bộ quyền của bài báo.

## Artifact

- Corpus: data/corpus/rag-vietnamese-v1/
- Manifest: data/manifests/rag-vietnamese-v1.json
- Ghi công/giấy phép: data/corpus/rag-vietnamese-v1/ATTRIBUTION.md
- Nguồn đọc: reference/reading-matrix.csv

Đếm hiện tại: **2 file ingest được** từ một upstream; **1 nguồn link-only**; **0 câu hỏi/đáp án gold**.

## Giới hạn và rủi ro

1. Một upstream không tạo được corpus đại diện; góc nhìn/cách trình bày có thể thiên lệch.
2. Hai Markdown không kiểm tra được OCR, bố cục PDF, ảnh, scan, hay độ bền với nhiều thể loại tài liệu.
3. Chưa có nhãn ground truth, nên không thể đo Recall/MRR/nDCG hoặc độ đúng câu trả lời trên seed này.
4. Một số con số trong nguồn upstream gắn với dataset/model bên ngoài; điều kiện và quyền sử dụng cần audit riêng trước khi tái sử dụng hoặc báo cáo.
5. HOU link-only có thể không tải được ở môi trường offline và không được ingest.
6. Chưa có người dùng/giảng viên duyệt corpus; đây chỉ là artifact Dev preview.

## Tiêu chí nghiệm thu đề xuất

AC-D10 được thêm vào danh sách nghiệm thu nhưng **chưa tick**. Để dùng corpus cho benchmark còn cần thêm nguồn độc lập có quyền rõ ràng, chốt phạm vi/độ phủ, tạo câu hỏi và bằng chứng theo schema, rồi có người thật rà nhãn. Không suy rộng từ seed này sang “RAG tiếng Việt nói chung”.

## Bước tiếp theo

Mở rộng nguồn có kiểm soát: tìm thêm tài liệu tiếng Việt về chunking, embedding, vector store, retrieval và reranking; ưu tiên paper/tài liệu có license tái sử dụng rõ. Audit riêng mỗi file trước khi ingest, sau đó mới thiết kế tập câu hỏi để đo.
