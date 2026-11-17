# M18 — Kết quả review vòng 1

**Verdict:** REQUEST CHANGES cho hợp đồng fail-closed về provenance. Không có Critical; 2 Important và 2 Minor. Reviewer xác nhận 26/26 SHA-256 trước/sau, HEAD không đổi; reviewer không chạy tests hoặc retrieval.

## Findings và xử lý

1. **Important — range checksum không khớp passage:** `retrieval_metrics.py` xác minh định dạng range nhưng không ràng buộc với `passage.source_sha256`, nên object mâu thuẫn có thể ghi nhận bằng chứng cho nhầm source. Đã sửa: validate checksum khai báo, mỗi range bắt buộc cùng checksum, passage chunk có range rỗng bị từ chối. Test phân biệt object sai provenance với hit irrelevant nhưng cùng checksum.
2. **Important — Document ID không bị ràng buộc với checksum:** adapter trước đây nhận document có checksum mới nhưng ID/maps cũ. Đã sửa: tại adapter kiểm tra convention `doc_` + 16 ký tự đầu checksum; thêm regression thay checksum trên document đã load.
3. **Minor — sort trước validate:** coalesce có thể ném AttributeError/TypeError cho item hỏng. Đã sửa: materialize và validate type/fields trước sort; thêm malformed-object/field test.
4. **Minor — separator report xuống dòng:** literal `\n\n` bị render thành xuống dòng bên trong inline code. Đã sửa về escape literal một dòng.

Chi tiết finding gốc do reviewer lưu trong kết quả M18 vòng 1 của phiên review; các dòng trên là log xử lý Dev, không thay đổi nội dung snapshot vòng 1.

## Kiểm chứng sau sửa

- TDD RED: 4 assertion regression mới thất bại trước implementation (coalesce invalid object, document relabel, inconsistent range checksum, empty range); các assertion còn lại trong focused suites pass.
- GREEN focused: **18 passed** (`test_source_mapping.py`, `test_chunk_passages.py`, `test_retrieval_metrics.py`).
- Full suite: **118 passed, 18 subtests passed**; `git diff --check` không có whitespace error.
- Chờ confirmation review read-only trên snapshot mới; RV-03/RV-05 và AC-C01/P02/M03 chưa được đóng.
