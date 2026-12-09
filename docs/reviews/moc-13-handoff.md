# Handoff review — mốc 13: đối chiếu phương pháp và kết quả bài RAG

- Phạm vi review: đối chiếu claim trong `report/05-doi-chieu-phuong-phap-bai-rag.md` với bài JORIT và trang/abstract CTU; kiểm tra cách ghi author-reported metrics, phạm vi đọc được, giới hạn suy luận, reading matrix, TIEN_DO, AC-L01/AC-D10/D11 và RV-07/RV-08/RV-09/RV-10.
- JORIT: audit các phần được liệt kê trong report từ PDF chính thức. Không tải corpus/qrels/mã nguồn, không tái lập số. Review cần phân biệt những gì bài báo nêu với những gì Dev suy luận hoặc không tìm thấy trong phần đã đọc.
- CTU: chỉ trang nhà xuất bản/abstract đọc được; PDF endpoint không trả nội dung phương pháp trích xuất được trong lượt audit. Không nâng claim abstract thành kết quả đã audit toàn văn; ViCH-QA giữ link-only.
- Corpus v2, manifest và các summary trong đó là snapshot lịch sử đã review ở M12. M13 chỉ bổ sung report; không sửa dữ liệu/corpus, không benchmark, OCR, ingestion, retrieval hay UI.
- Kiểm tra phạm vi: `report/05-doi-chieu-phuong-phap-bai-rag.md`, `TIEN_DO.md`, `docs/RUI_RO.md`, `reference/reading-matrix.csv`, `docs/TIEU_CHI_NGHIEM_THU.md`, `AGENTS.md`.
- AC-L01 chỉ giảm một phần; AC-D10/D11 không tick. RV-07 giảm một phần; RV-08/RV-09/RV-10 còn mở. Review không thay human review hay nghiệm thu nghiên cứu.
- Reviewer chỉ đọc, không sửa file. Trả findings có severity/path/evidence/AC/RV; xác nhận input hashes và HEAD đầu/cuối. Repo đóng băng trong lượt review.