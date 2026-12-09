# Báo cáo 12 — Vector index và vector store

**Ngày:** 17/11/2026  
**Mốc:** M20  
**Trạng thái:** nghiên cứu thuật toán/official docs; chưa chạy benchmark

## Kết luận nghiên cứu

Vector index và vector database/store là hai lớp khác nhau. Flat exact cho reference; HNSW/IVFFlat đánh đổi recall/latency/memory; storage platform thêm persistence, metadata/filter, CRUD và vận hành. Một ANN nhanh nhưng lọc sai, map sai Chunk hoặc trả stale Document vẫn làm RAG sai.

| Phương pháp | Tìm kiếm | Tham số chính | Điểm mạnh | Hạn chế / dùng khi |
|---|---|---|---|---|
| Flat exact | So mọi vector, O(Nd) query; vector float32 dùng 4Nd bytes | distance, top-k | Exact neighbor baseline, đơn giản; dùng khi corpus nhỏ hoặc làm chuẩn | Tuyến tính theo N, có thể chậm khi lớn |
| HNSW | Graph nhiều tầng, duyệt candidate từ tầng thưa xuống dày | M, efConstruction, efSearch | Speed–recall thường tốt; không train coarse clusters | Graph memory/build lớn; filtering và delete semantics phụ thuộc store |
| IVF-Flat | Gán vào nlist centroid, scan nprobe lists gần query | nlist, nprobe | Build nhanh/ít RAM hơn HNSW theo pgvector docs | Cần train sample đại diện; nprobe thấp mất recall, cao mất tốc độ |
| PQ/quantization | Nén vector/code; khoảng cách xấp xỉ | subquantizers/bits | Giảm storage/bandwidth | Recall có thể giảm; thí nghiệm riêng sau baseline |

IVF-Flat probing mọi lists rồi so full vectors cho kết quả exact theo cùng metric/precision; IVF-PQ vẫn xấp xỉ do quantization. HNSW paper mô tả phân tầng graph và logarithmic average scaling trong cấu trúc nghiên cứu; không phải bound SLA worst-case. FAISS docs cho Flat storage = 4d bytes/vector, HNSW cộng graph overhead, và ghi FAISS IndexHNSW không hỗ trợ removal. Không suy hạn chế này cho mọi vector store.

pgvector exact là default; HNSW trade query speed/recall tốt hơn IVFFlat nhưng build chậm/tốn memory hơn; IVF build nhanh/ít memory nhưng tradeoff search kém hơn. Docs cũng nêu filtered approximate scans có thể trả ít kết quả, cần iterative scans/partial index/partitioning. Qdrant có payload indexes và filterable HNSW; build thứ tự payload index trước ingest có thể quyết định filter-aware graph edges.

## Tách hai phép đo

- **ANN Recall@k:** overlap ANN/exact trên cùng vectors/metric/precision/query/filter. Sau filter dùng eligible unique set F và k_eff=min(k,|F|); denominator là k_eff, không phải k nếu eligible points ít hơn. Nếu k_eff=0 thì score null, ghi riêng số query rỗng. Báo số ANN results unique/eligible.
- **Relevance Recall@k/MRR/nDCG:** so với qrels người duyệt; exact nearest neighbors cũng có thể không relevant.
- **Operational:** build/ingest, p50/p95, throughput, RAM/disk, CRUD và filter selectivity.
- **Integrity:** ID → Chunk → Document checksum/source ranges; update/delete không để stale point.

Ties ở exact kth boundary dùng tie-aware credit: strict closer matches cộng min(matches at cutoff tie, remaining slots), chia k_eff; khai báo precision/tolerance trước. Filtered ANN so với filtered exact, không phải unfiltered baseline. Pre-filter chỉ chọn eligible set; exact hay ANN trên set đó là lựa chọn thuật toán riêng.

## So sánh hai storage design ban đầu

1. **FAISS + metadata sidecar:** local/offline, kiểm soát thuật toán và tiện cho Flat/HNSW. Sidecar phải đồng bộ atomic; crash có thể để vectors/metadata lệch; tự lo filter, update/delete và snapshot.
2. **PostgreSQL + pgvector:** SQL transaction/join/filter, exact mặc định và HNSW/IVFFlat; cần vận hành DB, hiểu planner, ANN filtering và index maintenance.
3. **Qdrant** là option mở rộng cho payload-filtered vector search; thêm service/backup/monitoring và không mặc định tốt hơn trên corpus nhỏ.

Chưa chọn store; so sánh phải cùng float32 vectors, IDs, payload, metric, filters, k, version/hardware và tính cả sidecar lookup.

## Protocol đề xuất

1. Chờ vectors fixed từ mốc embedding; exact Flat/exact SQL làm reference.
2. Sweep vài điểm HNSW (M/efConstruction/efSearch) và IVF (nlist/nprobe); log seed/training sample.
3. Chạy filter selectivity thấp/vừa/cao; mỗi cấu hình so filtered ANN với filtered exact.
4. Kiểm tra insert/upsert, sửa vector/source checksum, delete và không còn stale result.
5. Đo ít nhất hai kích thước cho claim scaling; synthetic load tách biệt relevance nếu corpus thật nhỏ.
6. Báo build/ingest time, query p50/p95/throughput, peak RAM/disk, ANN Recall@k, filter selectivity, warm/cold cache, repetitions và software version.
7. Giữ relevance metrics riêng; qrels và labels phải qua cổng người duyệt trước.

**Chưa chạy** vì embedding model chưa được chọn và qrels còn draft. AC-V01/V02/V03/V04 còn mở; chưa tuyên bố backend tốt nhất.

## Nguồn

- [HNSW paper](https://arxiv.org/abs/1603.09320)
- [FAISS index documentation](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes)
- [pgvector documentation](https://github.com/pgvector/pgvector)
- [Qdrant indexing](https://qdrant.tech/documentation/manage-data/indexing/)
- [Qdrant filtering](https://qdrant.tech/documentation/search-design/vector-search-filtering/)
