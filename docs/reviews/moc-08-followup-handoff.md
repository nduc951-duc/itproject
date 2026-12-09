# Handoff xác nhận — mốc 08

- Phạm vi: xử lý đúng hai finding từ lượt review 1; không mở benchmark/code.
- Finding MEDIUM: bổ sung độ phức tạp cho encode/storage/retrieval, DPR in-batch, và giải thích vì sao không nêu Big-O chung cho ANN/generation.
- Finding LOW: cập nhật RV-07; trạng thái risk vẫn mở, chỉ phản ánh đã đọc sâu chọn lọc hai paper.
- Files cập nhật sau lượt 1: `docs/hoc-cung-du-an/06-nen-tang-rag-goc-va-dpr.md`, `docs/RUI_RO.md`, `TIEN_DO.md`, `docs/reviews/moc-08-handoff.md`, review lượt 1.
- AC: AC-L02/RV-07 cần xác nhận; chưa tick AC-L01/L02.
- Reviewer cần soi lại assumptions của `O(Md)`, `O(B²d)`, top-K selection; kiểm tra Big-O được giới hạn đúng; RV-07 còn nêu rõ phần chưa học.
- Nguồn chính: RAG §2.5 và FAISS index docs cho decoding/HNSW parameters; DPR §3.2 cho batch matrix. Snapshot `moc-08-followup-scope.json` liệt kê HEAD/status/hash file.
- Không sửa repo trong lúc Reviewer lượt 2 chạy.