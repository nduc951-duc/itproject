# Corpus RAG tiếng Việt v2

**Trạng thái:** corpus học tập mở rộng, chưa phải bộ đánh giá hay benchmark. Ngày chốt nguồn: 17/11/2026.

v2 là phiên bản cộng thêm, kế thừa nguyên trạng hai tài liệu v1; không sửa nội dung, manifest hay giấy phép của v1. Xem manifest ở data/manifests/rag-vietnamese-v2.json để biết chính xác mỗi file, revision, license, provenance và checksum.

## Thành phần

- 2 tài liệu Nôm-VN được kế thừa từ v1 (Apache-2.0).
- 2 bài học tiếng Việt của Microsoft được sao snapshot theo commit (MIT). Cả hai là bản dịch có disclaimer Co-op Translator về dịch AI; cần người rà thuật ngữ. Tài liệu hướng dẫn phụ thuộc bối cảnh công nghệ của từng khóa học; không xem như mô tả trung lập của toàn ngành.
- 2 bản tóm lược nghiên cứu AI-assisted dạng draft tiếng Việt, soạn từ abstract/trang bài và chưa có người duyệt (CTU, CC BY-NC 4.0; Acadlore, CC BY 4.0). Đây không phải bản dịch/toàn văn; các claim định lượng được gắn nhãn tự báo cáo.

## Link-only, không ingest

- HOU DOI 10.59266/houjs.2026.1173: license tái phân phối chưa xác minh.
- ViHERMES: trang dataset yêu cầu đăng nhập/gửi form, có điều kiện truy cập và license CC BY-NC-SA 4.0. Chưa yêu cầu quyền truy cập, chưa tải, không sao chép QA/corpus. Chỉ ghi metadata/link.
- ViCH-QA: bài báo nói có benchmark, nhưng quyền truy cập/license riêng của dữ liệu chưa được xác minh; không ingest dữ liệu benchmark.

## Giới hạn

Sáu tài liệu gồm hai bản nguồn Nôm, hai hướng dẫn thực hành và hai tóm lược do đề tài viết. Chúng chưa tạo thành corpus đại diện; chưa có câu hỏi/gold evidence, chưa tạo split, chưa kiểm tra chất lượng chuyển đổi, và chưa chạy retrieval/benchmark. Chưa dùng bộ này để kết luận model, chunker hay vector store nào tốt hơn.

Đọc audit tại report/04-audit-mo-rong-corpus-rag-vietnamese-v2.md.
