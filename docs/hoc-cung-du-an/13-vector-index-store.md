# Bài 13 — Vector search và vector store: exact trước, ANN sau

**Cập nhật:** 17/11/2026 — đọc paper/official docs; chưa cài index/store, chưa chạy benchmark.

## 1. Phân biệt các tầng

- **Embedding** biến query/passage thành vector, quyết định hình học semantic.
- **Index/ANN algorithm** tìm các vectors gần query nhanh hơn exact scan, có thể mất neighbors.
- **Vector store/database** quản lý vectors cùng IDs, metadata, filtering, upsert/delete, persistence, transactions, backup và vận hành.
- **Relevance evaluation** kiểm tra kết quả có đúng evidence cho query; không thể suy từ ANN recall.

Một hệ thống cần mapping ổn định từ điểm index về Chunk, Document version/checksum và source ranges. Nếu tìm đúng vector nhưng map nhầm tài liệu hoặc stale metadata thì RAG vẫn đưa sai evidence.

## 2. Exact top-k — reference

Với query vector q và corpus vectors \(x_1,\ldots,x_N\), exact search tính distance/score với mọi vector rồi lấy k tốt nhất. Chi phí cho một query xấp xỉ \(O(Nd)\); bộ vector float32 tốn \(4Nd\) bytes, chưa kể IDs/metadata/index. Ví dụ 100,000 vectors × 1,024 chiều × 4 bytes ≈ 409.6 MB (≈390.6 MiB) chỉ cho vectors.

Ưu điểm: kết quả đối chứng đầy đủ theo metric/precision đã định; triển khai đơn giản; tốt cho corpus nhỏ và test. Nhược điểm: mỗi query đọc/so sánh toàn bộ corpus, chi phí tăng tuyến tính theo N; metadata/filters cần xử lý riêng trừ khi backend hỗ trợ.

Chọn distance trước khi build index:
- Cosine: hướng vector; phổ biến nếu norm khác nhau.
- Inner product/dot product: phụ thuộc norm, trừ khi vectors L2-normalized.
- L2: khoảng cách Euclidean.
Với vectors unit norm, cosine, dot-product ranking và squared L2 ranking tương đương về thứ tự; scores/thresholds vẫn có scale khác. Không dùng ANN với metric khác exact reference.

## 3. ANN algorithms

### Flat / exhaustive

Tính mọi distance rồi sort/select top-k. Đây không phải ANN; là ground truth top-k trong giới hạn precision và tie policy. FAISS IndexFlatL2/IP là ví dụ. Cosine có thể dùng IndexFlatIP sau normalize.

Dùng khi N nhỏ/vừa, làm exact baseline, hoặc khi throughput vẫn đáp ứng. Không cần train/build phức tạp; RAM/vector scan là chi phí chính. Với N nhỏ, ANN graph overhead có thể làm chậm hơn exact scan.

### HNSW

HNSW tạo đồ thị láng giềng nhiều tầng; tầng trên thưa để nhảy xa, tầng dưới dày để tinh chỉnh gần query. Search đi từ entry point tầng cao xuống tầng thấp và duy trì candidate list.

Các tham số thường gặp:
- **M**: số liên kết/neighbor tối đa; tăng M thường tăng recall và memory/build work.
- **efConstruction**: breadth trong lúc thêm điểm; cao hơn có thể tạo graph chất lượng hơn, đổi lấy thời gian build.
- **efSearch/ef**: breadth lúc query; tăng thường tăng recall và latency.
Trung bình bài gốc báo scaling kiểu logarithmic dưới cấu trúc/giả định của graph; đây không phải bảo đảm worst-case hay SLA.

Ưu: thường có speed–recall trade-off tốt; query nhanh ở recall cao; không cần clustering training như IVF; có thể insert dần tùy implementation. Nhược: graph tốn RAM/disk; build nặng; filter có thể làm graph traversal kém; delete/update semantics khác theo thư viện/store. FAISS IndexHNSW không hỗ trợ removal; điều đó không được suy rộng thành mọi HNSW store.

Dùng làm ứng viên ANN phổ thông khi corpus đủ lớn để exact scan chậm và RAM cho graph phù hợp. Không cần bật khi exact đã nhanh.

### IVF-Flat

IVF dùng coarse quantizer (thường k-means) gán mỗi vector vào một trong **nlist** inverted lists. Query tìm các centroid gần nhất, chỉ scan **nprobe** lists đã chọn rồi so distance với vector đầy đủ trong các lists đó.

- Tăng nlist: list nhỏ hơn, nhưng nếu query probe ít list thì càng dễ bỏ relevant ở cluster khác.
- Tăng nprobe: recall tốt hơn, nhưng scan nhiều hơn. Với IVF-Flat (lưu vectors đầy đủ), probe mọi inverted lists và so cùng metric/precision sẽ scan hết điểm, nên kết quả exact; backend có thể chuyển sang exhaustive scan thay vì dùng index. IVF-PQ/quantized variants vẫn xấp xỉ do mã nén.
- Cần đủ dữ liệu đại diện để train coarse quantizer. Train ít/sai distribution hoặc collection nhỏ dễ tạo index kém.
Ưu: build nhanh hơn, thường tốn ít memory hơn HNSW; phù hợp khi số vector lớn và batch/build workflow chấp nhận training. Nhược: thêm bước training, nhạy với nlist/nprobe/distribution, speed–recall thường kém HNSW theo pgvector docs.

### Quantization (chỉ khảo sát sau baseline)

Scalar/product/binary quantization nén representation để giảm RAM/bandwidth; approximate distance có thể giảm recall. Có thể rerank shortlist bằng full-precision vectors nếu giữ bản gốc. Đừng thêm nén trong bài so ANN cơ bản vì làm lẫn biến số. Đo vector/index bytes và recall sau khi exact/HNSW/IVF đã hiểu.

## 4. ANN Recall không phải relevance Recall

Với filter (hoặc toàn corpus nếu không filter), đặt \(F(q)\) là tập eligible IDs duy nhất và \(k_{eff}=\min(k,|F(q)|)\). Exact reference \(E_{k_{eff}}(q)\) là top \(k_{eff}\) theo metric/precision đã khóa; ANN output \(A_k(q)\) chỉ gồm IDs unique, eligible và thực sự trả về.

\[
R_{ANN}@k(q)=\frac{|A_k(q)\cap E_{k_{eff}}(q)|}{|E_{k_{eff}}(q)|}
\qquad \text{khi } k_{eff}>0
\]

Mẫu số là số neighbor exact có thể có, không phải requested k khi filter chỉ còn ít hơn k. Nếu \(k_{eff}=0\), Recall là null/undefined: báo riêng số query rỗng và loại khỏi macro theo chính sách ghi trước; không đổi thành 0 hoặc 1. Báo số ANN results eligible/unique so với \(k_{eff}\).

Để ties ở ngưỡng k không phạt kết quả có cùng khoảng cách:
- \(d_k\): khoảng cách của exact neighbor thứ \(k_{eff}\).
- \(S=\{x\in F: d(q,x)<d_k\}\); \(T=\{x\in F:d(q,x)=d_k\}\); số slot tại tie boundary \(r=k_{eff}-|S|\).
- Tie-aware \(ANNRecall@k=(|A_k\cap S|+\min(|A_k\cap T|,r))/k_{eff}\).
Dùng cùng metric và exact precision; nếu cần tolerance số học, khai báo trước. IDs phải unique và ANN result phải qua đúng filter.

Metric này chỉ đo ANN giữ neighbor nào mà exact metric đã xếp cao; exact top-k tự nó có thể không liên quan. Relevance Recall@k cần qrels độc lập được review. Báo hai loại riêng.

## 5. Filtering và metadata là một phần thuật toán

Filter theo Document, quyền truy cập, ngày, loại nguồn hay tenant có thể đổi tập tìm kiếm và làm recall tụt:
- **Pre-filter** giới hạn trước tập eligible candidates; sau đó có thể exact-score hoặc chạy ANN trên tập con. Exact cho neighbor đúng trong tập con nhưng có thể tốn khi tập lớn; ANN nhanh hơn nhưng vẫn có thể bỏ eligible neighbors.
- **Post-filter** lấy top-k toàn cục rồi loại điểm không đạt filter; có thể trả thiếu k dù collection có đủ kết quả phù hợp.
- Một số store tích hợp filtering vào ANN (ví dụ Qdrant filterable HNSW) hoặc planner chuyển sang exact scan nếu filter tập nhỏ. Cách làm này product/version-specific, cần đo filter selectivity thật.

Với pgvector HNSW/IVFFlat, docs cảnh báo filter WHERE được áp dụng sau approximate index scan; ví dụ filter selectivity 10% với ef_search 40 chỉ còn khoảng 4 row đạt filter trung bình trước iterative scan. Iterative scans tăng scan tới giới hạn cấu hình; partial index/partitioning là phương án khác. Với Qdrant, payload index cần tạo đúng field; filter-aware edges được tận dụng khi index có trước ingest, cấu hình sau có thể cần rebuild.

Với RAG, metadata phải gắn đúng scope:
- stable point_id, document_id + source checksum/version, chunk_id, embedding model/version/config, vector;
- metadata filterable (source name/type, collection/corpus, permissions nếu có);
- text and source evidence/ranges hoặc key trỏ tới record bền vững.
Chunk update/delete phải xóa hoặc thay embedding và metadata như một đơn vị nhất quán. Kiểm tra stale points, duplicate IDs và source-map sau CRUD.

## 6. So sánh storage design

| Thiết kế | Điểm mạnh | Điểm yếu/cần kiểm tra |
|---|---|---|
| FAISS index + SQLite/JSONL metadata sidecar | Local/offline, kiểm soát thuật toán, Flat làm exact reference, không cần DB server | Không phải database giao dịch; index và metadata có thể lệch nếu crash; filtering/deletes/locking/version snapshot phải tự xây |
| PostgreSQL + pgvector | SQL/transactions/joins/metadata filter; exact search mặc định; HNSW và IVFFlat; dễ kết hợp dữ liệu có cấu trúc | Cần vận hành DB; ANN filter semantics và planner ảnh hưởng candidate count; tuning/maintenance/migration là chi phí |
| Qdrant (option mở rộng) | Vector store chuyên dụng, payload indexes/filter-aware HNSW, dense/sparse support | Thêm service/backup/ACL/monitoring; filter behavior và version/settings cần đo; không mặc định thắng cho corpus nhỏ |

So sánh store phải giữ cùng vectors, IDs, payload, metric, filters, top-k và hardware. Nếu FAISS search vectors còn lookup metadata ngoài DB, timing end-to-end phải tính cả lookup; đừng chỉ so kernel search.

## 7. Thí nghiệm M20 (đề xuất, chưa chạy)

### Ma trận

1. Exact Flat là chuẩn.
2. HNSW sweep M/efConstruction/efSearch với vài điểm cấu hình; giữ model/vector set cố định.
3. IVF-Flat sweep nlist/nprobe, chỉ train từ cùng corpus vectors; lưu training sample/seed.
4. Nếu đánh giá store: FAISS+sidecar so pgvector, cùng float32 vectors; Qdrant là option nếu có tài nguyên, không bắt buộc vòng đầu.
5. Chạy unfiltered và filters source/type/date trên selectivity thấp/vừa/cao. Mỗi ANN config lưu filtered ANN recall so filtered exact top-k.
6. Upsert/update/delete theo checksum và xác nhận search không trả stale ID; verify payload/source map consistency.

### Kích thước và đo

- Trước tiên corpus thật đã cố định và có embedding; không suy scale từ corpus pilot quá nhỏ.
- Hai kích thước khi kết luận scaling (AC-V03). Nếu corpus nhỏ, dùng synthetic vector load riêng cho benchmark kỹ thuật và ghi rõ vector distribution/seed; synthetic không có evidence relevance nên không dùng kết luận quality.
- Ghi index build/ingest time, memory/disk, query p50/p95, throughput, CPU/RAM, filter selectivity, warm/cold cache và số lần chạy.
- Báo ANN Recall@k so exact cùng metric/precision; relevance metrics riêng khi qrels hợp lệ. Chọn điểm trên Pareto curve recall–latency–memory thay vì tối đa một chỉ số.
- Lưu version PostgreSQL/extension/FAISS/Qdrant, parameters, exact vectors hash, source/checksum map, query IDs và run manifest.

## 8. Quy tắc chọn

- Exact đạt latency/resource mục tiêu → giữ exact; đừng thêm hệ thống chưa cần.
- HNSW nếu cần recall/latency tốt, memory đủ, workload có nhiều query và policy filter ổn định.
- IVF nếu build/storage cost quan trọng, có đủ data train đại diện, chấp nhận tune nprobe.
- FAISS+sidecar nếu bài học là thuật toán local reproducible; pgvector nếu cần transaction/join/filter với quan hệ dữ liệu; Qdrant nếu filtering/high-scale vector workloads cần isolated service. Đây là giả thuyết thiết kế, kết quả phải đo.
- Đổi vector dimension/metric/normalization thường cần rebuild index và giữ mapping version; model change buộc re-embed.

## Tự kiểm tra

1. Exact top-k có thể có relevance thấp không? Có; nó là chuẩn nearest neighbors của vector space, không phải qrels.
2. Tăng efSearch làm gì? Tăng số candidates/exploration, thường recall cao hơn và latency cao hơn.
3. Vì sao IVF phải train sau khi đã có sample đại diện? Centroids/list assignment phụ thuộc phân phối vectors.
4. Query trả 3 kết quả sau filter dù k=5 nghĩa là gì? Filter/index scan có thể bỏ/loại quá nhiều; so filtered exact trước khi quy lỗi embedding.
5. Thêm HNSW có bắt buộc nhanh hơn Flat không? Không; corpus nhỏ có thể exact scan rẻ hơn graph traversal.
6. Mọi vector DB có giống semantics filter không? Không; pre/post/in-graph filtering khác nhau và phải kiểm tra version/config.

## Nguồn chính

- Malkov & Yashunin, [HNSW paper](https://arxiv.org/abs/1603.09320).
- [FAISS index catalog](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes).
- [pgvector official documentation](https://github.com/pgvector/pgvector).
- [Qdrant indexing documentation](https://qdrant.tech/documentation/manage-data/indexing/).
- [Qdrant filtered vector-search design](https://qdrant.tech/documentation/search-design/vector-search-filtering/).

## Trạng thái mốc

Đã đọc thuật toán/tài liệu vendor và thiết kế ma trận thử. Chưa cài vector store, tải embedding, benchmark, sửa code hay UI. AC-V01/V02/V03/V04 chưa đạt; chưa chốt backend. RV-01/RV-02/RV-09 vẫn chặn benchmark relevance/selection.
