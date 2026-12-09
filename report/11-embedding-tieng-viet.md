# Báo cáo 11 — Khảo sát embedding tiếng Việt

**Ngày:** 17/11/2026  
**Mốc:** M19  
**Trạng thái:** tổng hợp nghiên cứu; chưa benchmark repo

## Tóm tắt

Không có model “tốt nhất cho tiếng Việt” ngoài ngữ cảnh. VN-MTEB cho retrieval trên benchmark đa nhiệm phần lớn được dịch từ tiếng Anh. ViRE 2026 đánh giá IR qua nhiều miền và thấy hybrid dense+BM25 có rank tổng thể mạnh; Vietnamese_Embedding_v2 nổi bật trong legal. Những số này không chọn model thay cho corpus dự án.

## Kết quả benchmark công bố

| Model | Params | Dim | VN-MTEB Retrieval | Avg 6 task |
|---|---:|---:|---:|---:|
| gte-Qwen2-7B-instruct | 7B | 3584 | 46.05 | 65.84 |
| e5-Mistral-7B-instruct | 7B | 4096 | 41.73 | 67.67 |
| multilingual-e5-large-instruct | 560M | 1024 | 40.88 | 67.99 |
| BGE-M3 | 568M | 1024 | 39.84 | 64.90 |
| multilingual-e5-large non-instruct | 560M | 1024 | 37.65 | 63.87 |
| Vietnamese_Embedding v1 | 568M | 1024 | 34.18 | 63.34 |
| gte-multilingual-base | 305M | 768 | 38.38 | 65.22 |

VN-MTEB có 41 datasets/sáu task, trong đó retrieval 15 datasets. Average là sáu task, không phải retrieval. Phần lớn dữ liệu được dịch tự động; v2 không có trong bảng.

ViRE (6 miền/10 datasets) xếp multilingual-e5-large+BM25 thứ nhất overall, BGE-M3+BM25 thứ hai; Table 8 xếp Vietnamese_Embedding_v2 + TF–IDF đầu Legal; Vietnamese_Embedding_v2 + BM25 nhì Legal và nhì cross-domain. Đây là rank aggregation qua nhiều metric, không phải score tuyệt đối ghép với VN-MTEB.

Model card v2 tự báo cáo trên Legal Zalo 2021 training split MRR@10 0.8149, Accuracy@10 0.9578; tác giả tuyên bố model không train trên tập đó. Đây là tuyên bố chưa xác minh độc lập; cần kiểm tra script/provenance trước khi xem là đánh giá ngoài train.

## Ý nghĩa

- Dense encoder encode trước nên truy vấn nhanh, nhưng có thể yếu exact match cho mã/tên/số điều khoản; giữ BM25 làm baseline và thử hybrid.
- Khác checkpoint, query prefix, normalization, tokenizer, dimension hoặc chunk làm đổi không gian vector/index; phải version hóa và thường encode lại.
- Không lấy STS, điểm tổng MTEB hoặc model-card tự báo cáo để kết luận retrieval cho dự án.
- Shortlist giả thuyết: Vietnamese_Embedding_v2, multilingual-e5-large, BGE-M3 dense, Qwen3-Embedding-0.6B.

## Protocol local đề xuất

1. Chỉ chạy dev có qrels đã duyệt; test đóng.
2. Cố định corpus/chunk/query. Dựng source-character slice giống hệt cho mọi model bằng ranh giới lớn nhất trong budget mọi tokenizer sau instruction/prefix/special tokens; cấm silent truncation, lưu text hash và encoded extent.
3. Pin revision/license/tokenizer/pooling/prefix/dimension/normalization; exact search trước ANN.
4. Đóng passage-level qrels/version/denominator trước Recall/MRR/nDCG. Anchors không đủ nếu thiếu rule reviewed: evidence units AND trong set, OR giữa alternatives; adjudicate passage relevance/evidence_unit_ids.
5. Recall đếm unique passage IDs; MRR là passage relevant đầu tiên, không đo complete evidence. Multi-evidence thêm evidence-unit Recall@k macro/completeness. Overlap cùng source/unit chỉ một lần ở rank sớm nhất.
6. Unanswerable loại khỏi relevance denominator; answerability/refusal riêng. Source-range/evidence coverage là metric riêng.
7. Báo latency, RAM/VRAM/disk, slices và paired uncertainty; không chọn theo STS/MTEB tổng.
## Rủi ro và bước sau

RV-07 giảm ở embedding nhưng còn mở cho vector index/store, retrieval/hybrid, reranking, generation, end-to-end evaluation. RV-01/RV-08/RV-09 chặn benchmark cho tới khi corpus, labels và quyền dùng được rà. Tiếp theo M20: exact vector search, Flat/HNSW, ANN recall và trade-off latency/memory; chưa chọn vendor.

## Nguồn

- [VN-MTEB, Findings EACL 2026](https://aclanthology.org/2026.findings-eacl.86/)
- [Vietnamese IR across domains, Findings EACL 2026](https://aclanthology.org/2026.findings-eacl.110/)
- [Vietnamese_Embedding_v2](https://huggingface.co/AITeamVN/Vietnamese_Embedding_v2)
- [BGE-M3](https://huggingface.co/BAAI/bge-m3)
- [Qwen3-Embedding-0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)
- [multilingual-e5-large-instruct](https://huggingface.co/intfloat/multilingual-e5-large-instruct)
- [DPR](https://arxiv.org/abs/2004.04906)
