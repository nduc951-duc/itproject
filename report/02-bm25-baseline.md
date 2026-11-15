# Baseline BM25 — thử kỹ thuật trên dev

**Trạng thái: draft development preview, không phải kết quả benchmark chính thức.**
Ngày chạy: 15/11/2026. Không có bước sinh câu trả lời.

## Thiết kế

- Corpus: pilot-v1, 10 TXT cố định, chia 43 paragraph (bao gồm 10 tiêu đề).
- Tất cả 10 file được index, chỉ chấm 24 câu dev; không chấm test.
- Nhãn: agent-authored draft, chưa có duyệt độc lập.
- BM25: positive IDF, k1=1.2, b=0.75, top-k=5; không tuning.
- NFC/casefold/Unicode word runs, giữ dấu, không stopword hay Vietnamese word segmentation.
- Metric neo nguồn độc lập ID passage, hợp các khoảng nguồn và không cộng trùng bằng chứng.

## Artifact tái lập

- [Manifest cấu hình và checksum](experiments/bm25-dev-preview-01/manifest.json).
- [Summary nguyên bản](experiments/bm25-dev-preview-01/summary.json).
- Dự đoán đầy đủ trên máy: runs/2026-11-15-bm25-dev-preview-01/predictions.jsonl.
- Run directory được Git ignore; dùng lệnh ở bài 04 và thư mục mới để dựng lại.
- Bộ nguồn và nhãn được lưu trong repo; xem data/pilot/ATTRIBUTION.md về CC BY-SA 4.0.

## Số đo thực tế

Macro trung bình trên 22 câu dev có đáp án nháp; 2 câu không có đáp án bị loại khỏi các metric relevance:

| Số đo tại k=5 | Giá trị |
| --- | ---: |
| evidence_recall | 0.886364 |
| all_evidence_success | 0.863636 |
| source_document_recall | 0.931818 |
| source_document_rr (proxy theo nguồn) | 0.875000 |

Không chuyển các số này thành “độ chính xác RAG”. Không đánh giá generator, reranker, embedding hoặc chất lượng answer.

## Các trường hợp chưa lấy đủ bằng chứng

| ID | Tình huống | Evidence recall | All-evidence success | Source-document recall |
| --- | --- | ---: | ---: | ---: |
| pilot-010 | Hỏi NLP viết tắt của gì | 0 | 0 | 0 |
| pilot-031 | Quan hệ AI/học máy/học sâu từ hai tài liệu | 0 | 0 | 1 |
| pilot-032 | Đối chiếu NLP và thị giác máy tính | 0.5 | 0 | 0.5 |

pilot-031 là ví dụ rõ nhất: top-5 có file học sâu ở vị trí 4 và file học máy ở vị trí 5, nhưng các khoảng được lấy không chứa quote yêu cầu. Do đó đúng file vẫn không đủ bằng chứng.

pilot-010 không lấy được nguồn NLP trong top-5. Một giả thuyết cần kiểm tra sau khi duyệt nhãn: các từ chung trong câu hỏi có thể lấn át tín hiệu từ viết tắt. Chưa thử bỏ stopword, viết lại query hoặc thay embedding để tránh biến chẩn đoán thành kết luận chưa đo.

pilot-032 chỉ lấy được một phía bằng chứng của câu so sánh. Câu nhiều nguồn cần được chấm đủ tập bằng chứng, không chỉ có một đoạn liên quan.

## Giới hạn

- Corpus nhỏ, paragraph dài ngắn khác nhau, chưa có context budget cố định.
- Câu hỏi do agent soạn; nhiều câu tra cứu dễ, số lượng mỗi nhóm ít.
- Thiếu qrels ở cấp passage và nhãn relevance phân cấp nên chưa báo passage MRR/nDCG.
- Source-document RR dùng thứ hạng paragraph để xác định source hit đầu tiên; không phải một bảng xếp hạng document riêng.
- Chưa đo warm-up/lặp lại, nên không kết luận latency.
- Không có generator hoặc answerability detector; 2 câu ngoài phạm vi vẫn có kết quả tìm kiếm và chưa được chấm khả năng từ chối.
- Chưa thay đổi nhãn test hoặc dùng điểm test chọn cấu hình.

## Việc tiếp theo

Duyệt/cải thiện nhãn, hoàn thiện qrels hoặc phép đo evidence coverage trước khi so chunking; sau đó thêm tokenizer/thuật toán chia và giữ nguyên nguồn, câu hỏi, top-k cùng context budget khi so sánh.