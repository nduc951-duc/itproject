# Handoff review — mốc 11: seed corpus RAG tiếng Việt

- Phạm vi: kiểm tra quyền/provenance của 2 tài liệu Markdown được ingest, manifest/checksum, nguồn học thuật link-only, tiêu chí nghiệm thu và cập nhật tiến độ/rủi ro. Không sửa UI, không chạy OCR/retrieval/benchmark và không tạo nhãn.
- Nguồn được pin: Nôm-VN commit 2c99458ff55d7aa6b8c97398e2f0b1282efbcb73, Apache-2.0; corpus giữ nguyên docs/pipeline.md và trích đoạn docs/recipes.md dòng 535–669. License đầy đủ và attribution đi kèm.
- HOU DOI 10.59266/houjs.2026.1173 chỉ là link-only vì không thấy điều khoản tái phân phối mở rõ ràng trên các trang đã kiểm tra.
- Artifact chính: data/corpus/rag-vietnamese-v1/, data/manifests/rag-vietnamese-v1.json, report/03-corpus-rag-tieng-viet.md, reference/reading-matrix.csv, AC-D10 trong docs/TIEU_CHI_NGHIEM_THU.md, RV-09 trong docs/RUI_RO.md, M11 trong TIEN_DO.md.
- Phát hiện dòng cuối reading matrix ban đầu thiếu newline nên nối với dòng mới; đã sửa separator và xác nhận các hàng đúng 6 cột.
- Kiểm tra: JSON/CSV, source/checksum, Git blob SHA-1 cho snapshot đầy đủ docs/pipeline.md, giấy phép, ranh giới excerpt/fences và trạng thái AC/risk. Không chạy test suite hay benchmark.
- AC đề nghị: AC-D01 có thêm ví dụ source snapshot có hash/attribution/quyền rõ; AC-D10 mới được thêm nhưng chưa tick. Mọi AC khác giữ nguyên trạng thái.
- Rủi ro: RV-01/RV-07/RV-08/RV-09 còn mở; hai tài liệu cùng một upstream, chưa có gold questions hay nguồn OCR/ảnh.
- HEAD: 41befe172e618d9aa1be68d8d530905a05e07c96.
- Scope manifest: docs/reviews/moc-11-review-scope.json; scope SHA-256: c4cb8b23e9deb3fcfbdfc64b24abdccb55121b4852a6cf18574e5b05f53a0106; gồm 13 file input. Repo đóng băng trong lượt review.
- Reviewer tập trung: quyền sao chép Apache/license fulfillment, checksum/source revision, excerpt boundaries, tránh gọi seed là benchmark/đại diện, và tính nhất quán AC-D10/RV-09.
