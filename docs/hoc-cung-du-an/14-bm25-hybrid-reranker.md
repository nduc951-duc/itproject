# Bài 14 — BM25, dense, hybrid và reranker trong RAG tiếng Việt

**Cập nhật:** 17/11/2026 — tổng hợp paper/benchmark; chưa chạy so sánh trên corpus đề tài.

## Mục tiêu

Mốc 04 đã giới thiệu BM25 baseline và metric; M19 học encoder; M20 học exact/ANN/store. Bài này nối chúng thành pipeline retrieval hai giai đoạn, chỉ ra biến số nào phải cố định và cách đánh giá mà không nhầm “candidate tìm thấy” với “xếp hạng tốt”.

## 1. Lexical retrieval: BM25

BM25 xếp hạng tài liệu theo khớp query terms, có IDF và điều chỉnh tần suất term/độ dài tài liệu. Một dạng phổ biến:

\[
BM25(q,d)=\sum_{t\in q} IDF(t)
\frac{f(t,d)(k_1+1)}
{f(t,d)+k_1(1-b+b\frac{|d|}{avgdl})}
\]

\(f(t,d)\): số lần term xuất hiện; \(|d|\): độ dài; \(avgdl\): độ dài trung bình; \(k_1\) điều khiển bão hòa TF; \(b\) điều khiển chuẩn hóa độ dài. Một IDF variant phổ biến là \(\ln(1+\frac{N-df(t)+0.5}{df(t)+0.5})\); implementation khác có thể dùng công thức/độ làm trơn khác, phải ghi rõ.

BM25 không cần model vector hay GPU, giỏi khớp đúng tên/mã/điều khoản và dễ giải thích; yếu khi query dùng từ đồng nghĩa/paraphrase hoặc lỗi chữ. Kết quả phụ thuộc analyzer, tokenization, stopword/stemming và BM25 variant.

### Bẫy tiếng Việt và chunk

- Tiếng Việt dùng khoảng trắng giữa âm tiết; cụm từ nhiều âm tiết có thể bị tách thành các term riêng. Syllable-level tokenizer giúp giữ đúng chữ nguồn nhưng có thể thiếu tín hiệu đơn vị từ; word segmentation thay đổi term inventory. Cần so analyzer trên dev, lưu version và không bỏ dấu tùy tiện.
- Query và document phải qua cùng quy tắc normalization/tokenization; đo riêng nhóm thiếu dấu/viết tắt/tên riêng.
- BM25 trên chunks tính \(df\), \(N\), \(avgdl\) theo chunk collection. Đổi chunk size/overlap làm các thống kê và ranking đổi; không so chunk BM25 với document BM25 rồi quy hết khác biệt cho thuật toán.
- Overlap có thể tạo vài chunk gần như trùng và lặp cùng nguồn top-k. Lưu source IDs/ranges, báo unique evidence/source coverage và không đếm chunk duplicates thành bằng chứng độc lập.

## 2. Dense bi-encoder retrieval

Query và chunk encode độc lập; exact cosine/dot search lấy candidates. Có thể tìm paraphrase/semantic relation không có từ khóa trùng, nhưng có thể xếp thấp mã/tên/chữ hiếm hoặc câu query có cấu trúc. Kết quả thay đổi theo model, input instructions, vector dimension, metric/normalization và chunk; M19 đã định nghĩa cách so model công bằng.

## 3. Hybrid retrieval

Hybrid hợp lexical (BM25) với semantic (dense) để tận dụng tín hiệu bổ sung. Hai cách chính:

### Score interpolation

\[
s(d)=\alpha\,g(s_{BM25}(d))+(1-\alpha)\,h(s_{dense}(d))
\]

\(g,h\) xác định phép biến đổi score trước khi cộng. Vì raw BM25 và cosine có scale/phân bố khác nhau, baseline của nghiên cứu này dùng normalization đã ghi rõ; đây là lựa chọn kiểm soát, không phải điều kiện toán học bắt buộc cho mọi score fusion. Có thể thêm ablation identity/raw score với trọng số tune trên dev, nhưng phải ghi scale, candidate depth và cách xử lý document thiếu ở một list. Chọn phép biến đổi, \(\alpha\), candidate pool và tie policy trên dev; normalization theo từng query có thể làm score tương đối đổi khi pool đổi. Không tune trên test.

Ưu: giữ độ lớn score, weight interpretable nếu calibration tốt. Nhược: phép cộng raw scores không kiểm soát dễ bị một thang điểm lấn át; trọng số/normalizer phụ thuộc query và domain, cần ablation dev-tuned.

### Reciprocal Rank Fusion (RRF)

\[
RRF(d)=\sum_{m\in systems}\frac{w_m}{c+rank_m(d)}
\]

\(rank_m\) là thứ hạng của document trong từng hệ; missing candidates đóng góp 0; c làm giảm ảnh hưởng thứ hạng đầu. RRF không cần score scales tương thích, dễ ghép BM25 và dense. Nhược: bỏ độ lớn score, phụ thuộc cutoff/candidate depth và c, có thể đưa nhiều chunks từ cùng nguồn. Nếu dùng weighted RRF thì weights cũng phải khóa từ dev.

ViRE EACL 2026 dùng hybrid strategies và rank aggregation; hybrid multilingual-e5-large + BM25 có hạng overall cao, BGE-M3 + BM25 kế tiếp; Vietnamese_Embedding_v2 tốt ở legal. Đây là kết quả của các benchmark/datasets trong paper, không kết luận repo của nhóm.

## 4. Reranking

Cross-encoder nhận cặp \([query, passage]\) cùng lúc, cho scalar relevance score. Cross-attention giữa hai text giúp mô hình dùng tương tác term/semantic chi tiết hơn bi-encoder, nhưng query không thể precompute riêng cho mọi document. Với C candidates, phải score C cặp mỗi query; chi phí phụ thuộc số cặp, độ dài token, batching, model/hardware. Score không tự là xác suất nếu chưa calibration.

Reranker chỉ sắp lại candidate pool; nếu relevant passage không lọt vào pool thì reranker không thể cứu. Với cùng đơn vị relevance, qrels và denominator, Recall@k sau rerank không thể cao hơn candidate Recall@R của pool. Evidence coverage có giới hạn riêng: hợp source ranges trong pool rồi tính trên đúng tập source-evidence units/denominator của metric đó; không suy trần số học từ passage Recall sang evidence coverage. Bởi vậy:
1. first-stage retriever phải lấy đủ candidates R;
2. reranker ưu tiên passage đúng lên top-k cuối;
3. context selector chỉ đưa nguồn/evidence đủ tốt cho generator.

Bi-encoder rẻ/scale tốt để tìm rộng; cross-encoder thường dùng top-R rerank; ColBERT/late interaction giữ vector theo token để tương tác chi tiết hơn với chi phí lưu trữ/index lớn hơn bi-encoder. M21 tập trung cross-encoder; late interaction để so sâu riêng nếu tài nguyên cho phép.

### Vietnamese reranker candidate

BAAI/bge-reranker-v2-m3 model card mô tả cross-encoder multilingual, nhận query-document pair và trả score, dựa trên BGE-M3. “Multilingual” không chứng minh chất lượng tiếng Việt của model trên corpus nhóm. Cần kiểm tra revision/license/runtime và đo cùng qrels; không chuyển kết quả EACL ranking hay model card sang project result.

## 5. Candidate Recall và ranking quality trả lời câu hỏi khác nhau

- **Candidate recall@R:** trước reranker, có bao nhiêu relevant passage/evidence units lọt vào top R?
- **MRR/nDCG@k:** sau retrieval/rerank, relevant evidence được xếp sớm/tốt ra sao? Cần passage-level qrels frozen theo M19; MRR first relevant passage không có nghĩa multi-evidence đã đủ.
- **Evidence completeness/coverage:** top-k có lấy đủ requirement AND của ít nhất một evidence-set OR không; tính theo source anchors/versioned mapping.
- **Latency/cost:** retrieval, fusion, reranker pair count và end-to-end p50/p95; context token budget cố định.
- **Error split:** candidate miss (retriever không đưa vào) so với rerank miss (có trong pool nhưng còn ở hạng thấp).

Không báo một accuracy tổng thay mọi tầng. Reranker có thể tăng nDCG nhưng giảm recall nếu candidate pool quá nhỏ hoặc source dedup/filter thay đổi; báo đồng thời metrics.

## 6. Thí nghiệm đề xuất (chưa chạy)

### Các nhánh so sánh

A. BM25 current analyzer/variant; B. dense exact với model đã chọn; C. hybrid BM25+dense bằng RRF; D. score interpolation với normalization/α dev-tuned; E. rerank fixed hybrid candidate pool bằng cross-encoder.
- Cùng corpus snapshot, chunks, query IDs, approved qrels, metric unit, filter, context budget và hardware.
- Giữ candidate pool R cố định cho nhánh reranker; thử R nhỏ-vừa-lớn chỉ trên dev, ví dụ 20/50/100 nếu phần cứng chịu được.
- So no-rerank vs rerank trên chính pool và cùng top-k/context; giữ passage IDs và scores/log.
- BM25 k1/b/analyzer và fusion parameters tune dev riêng; test cuối không mở để chọn tham số.
- Dense uses exact search trước; ANN/store giữ fixed hoặc chưa đưa vào để không lẫn hiệu ứng.

### Bảng metrics

| Stage | Metrics cần báo |
|---|---|
| Candidate generator | passage Recall@R/evidence-unit coverage, count relevant qrels, candidate latency |
| Fusion/rerank | MRR@k, nDCG@k, evidence-unit completeness, query slice |
| End-to-end cost | total p50/p95, candidates scored, input tokens, memory/throughput |
| Robustness | exact code/name, paraphrase, missing diacritics/typo, multi-evidence, unanswerable |

Đánh giá multi-evidence theo M19: alternatives OR, requirements AND, overlap dedup; unanswerable không vào relevance retrieval denominator. Thực hiện paired comparison theo query; bootstrap nếu cỡ mẫu hợp lý. Lưu rankings trước/sau fusion, scores, candidate set và model revisions.

## 7. Quyết định tạm thời

Không chốt hybrid/reranker dựa leaderboard. Thí nghiệm sau nên bắt đầu bằng baseline BM25 hiện có, dense exact đã khóa, rồi RRF; weighted score fusion là nhánh riêng vì cần khóa phép biến đổi score, trọng số và missing-score policy; normalization là baseline được chọn trong protocol này. Reranker đo sau khi có candidate pool ổn định và approved qrels. Nếu latency/compute không đáp ứng, không thêm reranker chỉ vì paper/model card gợi ý.

## Tự kiểm tra

1. BM25 k1/b thay chunk size có giữ điểm so sánh không? Không; N/df/avgdl và term distribution theo chunks đổi.
2. Vì sao không cộng raw BM25 và cosine? Scale/phân phối không tương thích; cần normalizer/weight được khóa.
3. RRF khác weighted score fusion thế nào? Dùng rank thay raw scores nên ít nhạy score scale nhưng bỏ khoảng cách giữa scores.
4. Reranker có thể tìm passage ngoài top-R không? Không; nó chỉ sắp lại candidates.
5. Candidate Recall@R cao có đảm bảo reranked nDCG tốt không? Không; reranker có thể xếp sai.
6. ViRE hybrid hạng cao có chứng minh tiếng Việt legal/corpus này tốt nhất không? Không; chỉ phạm vi paper/dataset/config đã đánh giá.

## Nguồn

- Robertson & Zaragoza, [The Probabilistic Relevance Framework: BM25 and Beyond](https://doi.org/10.1561/1500000019).
- Cormack, Clarke & Büttcher, [Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods](https://doi.org/10.1145/1571941.1572114).
- Nogueira & Cho, [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085).
- Khattab & Zaharia, [ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT](https://arxiv.org/abs/2004.12832).
- Nguyen & Quan, [Vietnamese IR across domains, Findings EACL 2026](https://aclanthology.org/2026.findings-eacl.110/).
- [BGE Reranker v2 M3 model card](https://huggingface.co/BAAI/bge-reranker-v2-m3).

## Trạng thái mốc

Đã đọc nguồn và thiết kế protocol; chưa chạy BM25/dense/hybrid/reranker so sánh hoặc tải model. AC-T01/T02/T03/T04 chưa đạt cấp nghiệm thu; nhãn và qrels còn draft. M22 kế tiếp: generator/answer evaluation and citation faithfulness.
