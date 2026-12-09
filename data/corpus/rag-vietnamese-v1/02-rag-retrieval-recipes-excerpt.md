
## Recipe retrieval

### Build index RAG VN — config chất lượng cao

Lựa chọn embedder chi phối chất lượng retrieval VN. Dùng embedder
được huấn luyện cho retrieval, không dùng default huấn luyện cho STS:

```bash
pip install "nom-vn[embeddings,nlp]"   # thêm sentence-transformers + underthesea
```

```python
from nom.embeddings import BKaiEmbedder
from nom.retrieve import DenseRetriever, BM25Retriever, HybridRetriever

embedder = BKaiEmbedder(device="cuda")   # hoặc "cpu", "mps"
docs = ["Hợp đồng số 02/HĐ/2025...", "Đối tác A: Công ty Cổ phần..."]

dense = DenseRetriever(embedder=embedder)
dense.fit(docs)
hits = dense.search("hợp đồng có phạt vi phạm không?", top_k=5)
```

**Vì sao bkai chứ không phải dangvantuan?** Trên Zalo Legal QA 5 k:

- `bkai-foundation-models/vietnamese-bi-encoder`: R@1 76.25 %, R@10 98.75 %
- `dangvantuan/vietnamese-embedding`: R@1 35.00 %, R@10 67.50 %

bkai train với `MultipleNegativesRankingLoss` trên cặp Q→Doc retrieval;
dangvantuan train trên STS (similarity đối xứng) — sai task. Mô hình
bkai auto-apply word segmentation underthesea (từ multi-syllable nối
bằng `_`) nên bạn không phải làm.

### Retrieval hybrid (BM25 + dense)

```python
from nom.retrieve import BM25Retriever, DenseRetriever, HybridRetriever

bm25 = BM25Retriever()
bm25.fit(docs)

dense = DenseRetriever(embedder=BKaiEmbedder())
dense.fit(docs)

hybrid = HybridRetriever([bm25, dense])
hits = hybrid.search("…", top_k=10)
```

Hybrid dùng Reciprocal Rank Fusion. Trên corpus Zalo Legal 61 k đầy đủ:

| Stage | recall@10 |
|---|---:|
| BM25 đơn | 0.78 |
| Dense đơn (`dangvantuan`) | 0.54 |
| Hybrid RRF | 0.78 |
| **Hybrid + reranker** | **0.87** |

BM25 **cạnh tranh đến giật mình** ở quy mô corpus nhỏ (subset 5 k
chạm R@1 = 0.76) nhưng các stage dense + reranker trở nên quan trọng
hơn khi pool distractor lớn lên.

### Thêm reranking cross-encoder

```bash
pip install "nom-vn[reranker]"
```

```python
from nom.rag import RAG
from nom.embeddings import BKaiEmbedder
from nom.llm import Ollama

rag = RAG.from_documents(
    docs,
    embedder=BKaiEmbedder(device="cuda"),
    llm=Ollama(model="qwen3:8b"),
    rerank=True,            # thêm BAAI/bge-reranker-v2-m3 mặc định
    rerank_candidates=30,   # rerank top-30 từ hybrid
    rerank_keep=5,          # pass top-5 cho LLM
)
answer = rag.ask("Trong các hợp đồng đã ký, có điều khoản phạt nào?")
```

Reranker mặc định là `BAAI/bge-reranker-v2-m3` (Apache, 568 M).
Đưa R@1 lên ~86 % trên Zalo Legal 5 k. `namdp-ptit/ViRanker` (Apache,
600 M, VN-specialized) trong khoảng 1.3 pp — pass `reranker="namdp-ptit/ViRanker"`
nếu muốn variant VN-tuned.

### BM25 nhanh trên corpus lớn

```python
from nom.retrieve import BM25Retriever

bm25 = BM25Retriever()
bm25.fit(corpus_of_60k_docs)   # ~5 giây cho 60k bài viết pháp lý
hits = bm25.search("Trình tự thoả thuận thông số kỹ thuật...", top_k=10)
# 0.7 ms mỗi query — backed bởi bm25s (công thức Lucene, scipy.sparse)
```

Việc đổi v0.2.6 sang `bm25s` cho **tăng tốc 607×** với recall y hệt
bit so với implementation pure-Python v0.2.5. Không tốn chất lượng.

---

## Recipe RAG

### RAG một dòng trên tài liệu local

```python
from nom.rag import RAG
from nom.llm import Ollama

rag = RAG.from_documents(
    ["contract.pdf", "letter.docx", "Hợp đồng số HD-001..."],
    llm=Ollama(model="qwen3:8b"),
)

answer = rag.ask("Có bao nhiêu hợp đồng có phạt vi phạm?")
print(answer.text)
print(answer.citations)   # [(doc_idx, chunk_idx, score, text), ...]
```

Mặc định dùng `dangvantuan/vietnamese-embedding` cho tương thích cache.
**Override sang `BKaiEmbedder` để +41 pp R@1 trên retrieval:**

```python
from nom.embeddings import BKaiEmbedder

rag = RAG.from_documents(
    docs,
    embedder=BKaiEmbedder(device="cuda"),
    llm=Ollama(model="qwen3:8b"),
)
```