# Báo cáo 13 — BM25, dense, hybrid và reranking

**Ngày:** 17/11/2026  
**Mốc:** M21  
**Trạng thái:** tổng hợp phương pháp và thiết kế thử nghiệm; chưa benchmark dự án

## Kết luận

Retrieval nhiều tầng tách recall candidates khỏi ranking: BM25/dense/hybrid tìm rộng; cross-encoder sắp lại top-R. Reranker không khôi phục được evidence vắng khỏi pool. Cần đo candidate recall trước, MRR/nDCG và evidence completeness sau, latency/cost toàn stage song song.

## So sánh

| Phương pháp | Tín hiệu | Ưu điểm | Hạn chế | Đo khi nào |
|---|---|---|---|---|
| BM25 | term frequency, IDF, độ dài | no embedding, nhanh, dễ giải thích, tốt exact terms/codes | phụ thuộc analyzer; yếu synonym/paraphrase; chunk stats đổi khi strategy đổi | baseline lexical, keyword/code queries |
| Dense bi-encoder | similarity vectors query/chunk độc lập | semantic recall, encode corpus trước | exact term có thể yếu; cần model/vector index; model Vietnamese phải đo | semantic/paraphrase |
| Score hybrid | normalized score từ nhiều retriever | kết hợp magnitude khi calibration tốt | raw score scales không tương thích; normalizer/weight nhạy | khi dev cho chọn normalization/fusion weight |
| RRF | reciprocal rank nhiều lists | không cần score normalization | bỏ score gap; nhạy cutoff/c, duplicate chunks | baseline fusion đơn giản |
| Cross-encoder rerank | pair query+passage interaction | semantic/term interaction chi tiết | chấm mọi candidate; latency/token/model cost; không cứu candidate miss | rerank pool R cố định |
| ColBERT late interaction | vectors contextualized theo token | interaction chi tiết, có thể search collection trực tiếp | vectors/index lớn, phức tạp hơn single-vector dense | nhánh nâng cao nếu compute đủ |

## Quy tắc fairness

- BM25 trên chunk collection có N/df/avgdl riêng; không so analyzer/chunk strategy thay đổi mà gán gain cho embedding.
- Cùng model/chunk/query/filter và qrels. BM25 query/document analyzer/version; dense model/revision/prefix/metric; fusion equation/normalization/weights; reranker model revision, truncation and input token format đều phải log.
- Baseline score fusion dùng normalizer được khai báo; đây là lựa chọn thiết kế, không phải quy luật bắt buộc. Có thể kiểm tra identity/raw score như ablation với trọng số tune trên dev; phải ghi score scales, candidate depths và missing-score policy. RRF formula: sum of 1/(c+rank), có thể weight từng retriever.
- Reranker so trên fixed union candidate pool R, cùng final k/context budget. Với cùng đơn vị relevance và denominator, final Recall@k không vượt candidate Recall@R. Evidence coverage có ceiling riêng theo source-range union trong pool và tập evidence units/denominator đã định nghĩa; không suy ra trực tiếp từ passage Recall.
- Vietnamese-specific slices gồm syllable/word segmentation, dấu/thiếu dấu, abbreviation, proper names/codes, paraphrase, multi-evidence, unanswerable.

## Metrics/protocol đề xuất

1. Candidate generation: passage Recall@R và evidence-unit coverage/recall theo qrels đã duyệt.
2. Ranking: MRR@k/nDCG@k trên frozen passage-level qrels; evidence completeness riêng cho AND/OR multi-answer units.
3. Error split: retriever miss so với reranker order miss.
4. Cost: latency per stage, total p50/p95, candidates scored, pair token count, throughput/memory.
5. Compare BM25 baseline, dense exact, RRF hybrid, normalized weighted fusion and rerank-on-fixed-pool; tune k1/b, alpha, R on dev only.
6. Hold model/hardware/corpus/chunk/filter/context fixed, paired query IDs, bootstrap when sample size supports it; final test stays closed.

Chưa chạy vì qrels chưa human approved và model chưa được khóa; không có project retrieval score. AC-T01–T04 vẫn mở.

## Nguồn

- [BM25 and Beyond](https://doi.org/10.1561/1500000019)
- [Reciprocal Rank Fusion paper](https://doi.org/10.1145/1571941.1572114)
- [Passage Re-ranking with BERT](https://arxiv.org/abs/1901.04085)
- [ColBERT paper](https://arxiv.org/abs/2004.12832)
- [Vietnamese IR multi-domain study, EACL 2026](https://aclanthology.org/2026.findings-eacl.110/)
- [BGE Reranker v2 M3 card](https://huggingface.co/BAAI/bge-reranker-v2-m3)
