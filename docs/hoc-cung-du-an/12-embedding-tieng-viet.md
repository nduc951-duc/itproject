# Bài 12 — Embedding tiếng Việt: chọn mô hình bằng bằng chứng

**Cập nhật:** 17/11/2026 — khảo sát tài liệu và benchmark công bố; chưa chạy trên corpus repo, chưa chốt model.

## Mục tiêu và giới hạn

Bài này giải thích embedding bi-encoder, xem bằng chứng liên quan tiếng Việt, lập shortlist và đề xuất phép thử công bằng. Không có model “tốt nhất cho tiếng Việt” ở mọi miền: chất lượng phụ thuộc tài liệu, query, chunk, tokenizer, query instruction, cách xử lý tên/mã, BM25 fusion và qrels.

Các con số dưới đây thuộc benchmark/model card, không thuộc dự án. Corpus nhãn hiện vẫn draft, chưa có human-approved labels nên chưa được benchmark để chọn model.

## 1. Bi-encoder hoạt động thế nào?

Encoder ánh xạ query và passage độc lập:

\[
\mathbf q=f_\theta(q),\quad\mathbf p=f_\theta(p)
\]

Mã hóa trước các passage thành vectors, rồi xếp hạng bằng dot product hoặc cosine. Nếu vectors đã L2-normalize, cosine bằng dot product. Similarity dùng để sắp thứ tự, không phải xác suất liên quan; không dùng cùng ngưỡng score cho các model khác nhau khi chưa hiệu chuẩn.

Exact scoring trên N passages, chiều d, tốn O(Nd); lưu dense vectors tốn O(Nd). Exact search phù hợp làm reference và có thể đủ ở corpus nhỏ. ANN giảm công tìm nhưng có thể bỏ sót láng giềng; ANN Recall@k so với exact phải tách khỏi relevance Recall@k.

Đổi checkpoint, tokenizer, pooling, normalization, dimension, prefix hoặc chunk có thể làm vectors/index không tương thích. Khi đổi encoder phải encode lại cả corpus; ghi revision/config vào manifest.

## 2. Huấn luyện và điểm yếu

Một loss contrastive điển hình kéo query gần positive và xa negative:

\[
L=-\frac1{|B|}\sum_i \log\frac{\exp(s(q_i,p_i^+)/\tau)}
{\sum_{j\in B}\exp(s(q_i,p_j)/\tau)}
\]

B là batch, s là similarity, τ là temperature. Passage khác trong batch thường làm negatives; nếu nó cũng trả lời đúng thì trở thành false negative. DPR là ví dụ dual-encoder có in-batch negatives. Fine-tuning tiếng Việt có thể thêm hard negatives/miền cụ thể nhưng có nguy cơ chuyên biệt hóa quá mức.

Bi-encoder nhanh vì passage encode trước. Một vector nén đoạn văn có thể yếu với exact match như mã, số điều khoản và tên hiếm; BM25 bổ sung tín hiệu lexical. Late interaction/multi-vector giữ nhiều tín hiệu token hơn nhưng tăng lưu trữ và scoring, do đó cần xem như một phương pháp retrieval khác.

## 3. Bằng chứng định lượng

### VN-MTEB

VN-MTEB có 41 datasets, 6 task: retrieval, reranking, classification, clustering, pair classification và semantic similarity. Phần lớn sample được dịch từ MTEB tiếng Anh bằng pipeline tự động có LLM dịch/lọc. Hữu ích để sàng lọc nhiều task, nhưng translation/domain shift làm nó khác văn bản gốc Việt và corpus của nhóm.

Bảng là cột Retrieval tổng hợp 15 datasets của paper; Avg là trung bình 6 task:

| Model trong paper | Params | Dim | Retrieval | Avg 6 task |
|---|---:|---:|---:|---:|
| gte-Qwen2-7B-instruct | 7B | 3584 | 46.05 | 65.84 |
| e5-Mistral-7B-instruct | 7B | 4096 | 41.73 | 67.67 |
| m-e5-large-instruct | 560M | 1024 | 40.88 | 67.99 |
| bge-m3 | 568M | 1024 | 39.84 | 64.90 |
| m-e5-large | 560M | 1024 | 37.65 | 63.87 |
| Vietnamese_Embedding v1 | 568M | 1024 | 34.18 | 63.34 |
| gte-multilingual-base | 305M | 768 | 38.38 | 65.22 |

Không được đọc Avg thay Retrieval. Vietnamese_Embedding_v2 không nằm trong bảng nên không gán điểm v1 cho v2. Quan sát model lớn/RoPE/instruction có ích trong benchmark, nhưng không chứng minh ưu thế ở mọi corpus.

### ViRE: truy hồi Việt ngữ đa miền

Findings EACL 2026 đánh giá lexical, neural sparse, late interaction, dense và hybrid trên 6 miền/10 datasets. Theo rank aggregation, top ba overall là multilingual-e5-large + BM25, bge-m3 + BM25, jina-v3 + BM25. Trong Table 8, Vietnamese_Embedding_v2 + TF–IDF đứng đầu Legal; Vietnamese_Embedding_v2 + BM25 đứng nhì Legal và nhì cross-domain.

Đây là thứ hạng aggregate qua nhiều metric/dataset, không phải score tuyệt đối để ghép với VN-MTEB. Paper gợi ý nên thử dense + BM25 và báo theo miền; không cho phép chọn luôn một model cho corpus dự án.

### Model card v2

AITeamVN Vietnamese_Embedding_v2 ghi base BGE-M3, 1024 chiều, tối đa 2048 tokens, dot product, Vietnamese, license Apache-2.0, 1.1M triplets. Card tự báo cáo trên Legal Zalo 2021 training split: MRR@10=0.8149, Accuracy@10=0.9578; tác giả tuyên bố model không được train trên tập đó. Tuyên bố chưa được xác minh độc lập; cần kiểm tra script/provenance trước khi xem là đánh giá ngoài train. Một miền pháp lý không đại diện RAG nói chung.

## 4. Shortlist giả thuyết

| Ứng viên | Lý do | Rủi ro |
|---|---|---|
| AITeamVN/Vietnamese_Embedding_v2 | Encoder Việt; ViRE có kết quả tốt ở legal; card Apache-2.0 | Có thể lệch miền; xác minh provenance score |
| intfloat/multilingual-e5-large | ViRE: hybrid với BM25 đứng đầu aggregate overall | Không nhầm với checkpoint instruct; pin input format |
| BAAI/bge-m3, dense mode | VN-MTEB Retrieval 39.84; ViRE hybrid hạng hai | Tách dense khỏi sparse/multi-vector để so công bằng |
| Qwen/Qwen3-Embedding-0.6B | 100+ languages, context 32k, dim tới 1024, Apache-2.0 | Chưa thấy số Việt ngữ cùng protocol trong nguồn mốc này |
| intfloat/multilingual-e5-large-instruct | VN-MTEB Retrieval 40.88 | Query instruction khác; không ghép điểm với non-instruct |

Vòng đầu có thể chọn bốn model đầu, nhưng đó là ứng viên chứ chưa phải kết luận. AC-B01 chưa đạt: cần pin revision/license/runtime và đánh giá tối thiểu ba model trên corpus/query được duyệt.

## 5. Protocol đánh giá công bằng

**Khóa trước khi chạy**

1. Cố định snapshot corpus, chunk strategy và query IDs.
2. Tạo passage/query source slice giống hệt cho mọi model ở ranh giới ký tự. Tìm ranh giới lớn nhất nằm trong token budget của mọi tokenizer sau khi tính instruction/prefix/special tokens; cấm silent truncation. Lưu text hash và encoded character extent. Long-context là thí nghiệm riêng với source extent đồng đẳng.
3. Chỉ chạy dev có qrels được duyệt; test đóng. Với draft chỉ smoke-test kỹ thuật. Pin revision/license, dependencies, tokenizer/pooling, query/passage format, dimension, normalization và scoring function.
4. Exact dot/cosine trước ANN; ANN recall so với exact riêng relevance recall.

**Metrics, qrels và slices**

- Trước metric, đóng băng version passage-level query–passage judgments và denominator. Source anchors đơn thuần chưa đủ. Nếu derive từ anchors, cần rule được review/version hóa, lưu evidence_unit_ids, AND trong một evidence set và OR giữa alternative sets; reviewer xác nhận passage hỗ trợ unit.
- Passage Recall@k đếm unique relevant passage IDs theo qrels. MRR@10 là hạng passage relevant đầu tiên, không phải độ đủ chứng cứ. Với multi-evidence, báo evidence-unit Recall@k macro và completeness: alternative set hoàn tất khi mọi AND-unit được lấy. Overlapping chunks/ranges cùng source checksum + unit chỉ tính một lần ở rank sớm nhất.
- Unanswerable loại khỏi relevance retrieval denominator; answerability/refusal chấm riêng. Source-range/evidence coverage là metric riêng, không gọi answer accuracy. Anchor ngoài encoded extent không tính là evidence encoder đã thấy.
- Đo encode/query time, throughput, p50/p95 sau warm-up/nhiều lượt, peak RAM/VRAM, model/index disk, hardware và batch/cache.
- Tách paraphrase, exact keyword/mã/số điều khoản, tên riêng, multi-evidence, thiếu dấu/viết tắt/typo, answerable/unanswerable. Tách retrieval miss khỏi ranking miss; dense-only/BM25-only đối chứng, hybrid ghi công thức/weight.
- Cùng query IDs; paired bootstrap nếu đủ mẫu; báo n theo nhóm.
## Rủi ro và điều kiện dừng

- Log hiện ghi 40 câu pilot draft và 0 câu human-approved; benchmark kết luận/model selection bị chặn.
- Corpus v1/v2 cần human audit về nguồn, quyền dùng, coverage, factuality; document tồn tại không tự trở thành qrel đúng.
- VN-MTEB có translation shift; model card thường tự báo cáo; ViRE rộng hơn nhưng vẫn không phải corpus dự án.
- Trước tải model, pin license/revision và ước tính disk/RAM/GPU; không gọi API tính phí mặc định.
- Giữ nguyên dấu và Unicode tiếng Việt; query thiếu dấu/viết tắt là slice riêng, không bỏ dấu toàn corpus.

## Tự kiểm tra

1. VN-MTEB Retrieval 40.88 có chứng minh m-e5-large-instruct thắng Vietnamese_Embedding_v2 không? Không: v2 không có trong bảng.
2. ViRE xếp multilingual-e5-large + BM25 hạng nhất thì có chốt luôn? Không: rank thuộc datasets của paper, qrels đề tài chưa duyệt.
3. Similarity 0.9 có nghĩa 90% liên quan không? Không; score không phải probability đã calibration.
4. ANN tụt Recall@k khi encoder giữ nguyên vì sao? Approximate search có thể bỏ láng giềng so với exact.
5. Đổi encoder có cần encode lại corpus? Có, vector spaces khác nhau.

## Tài liệu đọc

- [VN-MTEB, Findings EACL 2026](https://aclanthology.org/2026.findings-eacl.86/)
- [Which Works Best for Vietnamese?, Findings EACL 2026](https://aclanthology.org/2026.findings-eacl.110/)
- [Vietnamese_Embedding_v2 model card](https://huggingface.co/AITeamVN/Vietnamese_Embedding_v2)
- [BGE-M3 model card/paper](https://huggingface.co/BAAI/bge-m3)
- [Qwen3-Embedding-0.6B model card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)
- [multilingual-e5-large-instruct model card](https://huggingface.co/intfloat/multilingual-e5-large-instruct)
- Karpukhin et al., [Dense Passage Retrieval](https://arxiv.org/abs/2004.04906)

## Trạng thái mốc

Reading note/report và protocol đã soạn; chưa tải weights, chạy inference/benchmark, sửa code/UI. AC-B01/B02/B03 và AC-L01/L02/L03 chưa đạt cấp dự án. Reviewer cần rà nội dung trước khi xác nhận mốc.
