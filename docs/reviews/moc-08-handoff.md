# Handoff review — mốc 08: nền tảng RAG gốc và DPR

- Phạm vi: đọc các phần đã nêu của paper RAG 2020 và DPR 2020, viết một bài học tiếng Việt; không sửa UI, không code, không benchmark.
- Lượt 1 review snapshot: `moc-08-review-scope.json`, 19/19 SHA khớp, HEAD `41befe172e618d9aa1be68d8d530905a05e07c96`; scope SHA `5d58eac9c752bf7a04073f926f331e0d078ca8dcb584711b5044942e3fb59928`.
- Phản biện lượt 1 được lưu ở `moc-08-review.md`; lượt xác nhận dùng snapshot mới `moc-08-followup-scope.json`.
- File thay đổi: `docs/hoc-cung-du-an/06-nen-tang-rag-goc-va-dpr.md`, `reference/reading-matrix.csv`, `TIEN_DO.md`, handoff và scope manifest này.
- Nguồn primary đã đọc: NeurIPS RAG PDF — Abstract, §1, §2.1–2.5, §3.1–3.2, §4.5, §6; Table 1/2/6. ACL Anthology DPR PDF — §1–§5.2, Eq. (1)/(2), Table 2 (reading matrix ghi giới hạn cụ thể).
- AC đề nghị xem: AC-L01 và AC-L02; đây là đề nghị review, chưa tick đạt.
- Rủi ro: RV-01/RV-02/RV-03/RV-05/RV-07 vẫn mở.
- Reviewer lượt 2 cần soi: phần độ phức tạp đã thêm có giả định đúng và tránh hứa Big-O chung cho HNSW/generation không; RV-07 đã phản ánh đúng phần đã học và phần còn thiếu chưa; kiểm tra lại finding cũ đã được xử lý.
- Bản ví dụ tính tay trong Bài 06 được đánh dấu giả định; kiểm tra lại số 0.146 và 0.2244.
- Hạn chế: không tái hiện paper, không chạy benchmark, chưa rà soát mọi phụ lục và không suy kết quả sang tiếng Việt.
- Khi scope manifest được tạo, đóng băng repo cho tới khi Reviewer kết thúc.
