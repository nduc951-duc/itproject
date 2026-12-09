# Bài 06 — Nền tảng RAG gốc và DPR

## Mục tiêu bài học

Sau bài này, bạn cần phân biệt được hai việc thường bị gọi gộp là “RAG”: **truy xuất passage** và **mô hình sinh có tích hợp biến tài liệu tiềm ẩn**. Bài đọc hai công trình gốc năm 2020; không xem lại chúng như kiến trúc bắt buộc của mọi hệ thống RAG hiện nay.

Nguồn chính là bản toàn văn của [RAG — Lewis et al., NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf) và [DPR — Karpukhin et al., EMNLP 2020](https://aclanthology.org/2020.emnlp-main.550.pdf). Dẫn mục và số phương trình theo bài báo để dễ tìm, kể cả khi số trang PDF của phiên bản lưu trữ khác nhau.

## 1. Hai câu hỏi nghiên cứu

### RAG: dùng bộ nhớ ngoài khi sinh văn bản như thế nào?

Ngôn ngữ đã tiền huấn luyện lưu nhiều tri thức trong tham số, nhưng cập nhật tri thức hoặc lần lại căn cứ cho một dự đoán không đơn giản. RAG nghiên cứu cách ghép bộ nhớ tham số của mô hình seq2seq với bộ nhớ ngoài có thể truy vấn, rồi sinh đầu ra bằng cách lấy trung bình xác suất qua các tài liệu được truy xuất. Đây là một mô hình xác suất huấn luyện được; không chỉ là “tìm vài đoạn rồi nối vào prompt”. (RAG, Abstract và §1.)

### DPR: dense retriever có thể học từ câu hỏi và passage có nhãn không?

Open-domain QA có hai phần: tìm một tập passage nhỏ từ kho lớn, sau đó đọc các passage đó để trả lời. BM25 hiệu quả khi câu hỏi và passage dùng từ giống nhau, nhưng có thể bỏ lỡ cách diễn đạt lại hoặc từ đồng nghĩa. DPR đặt câu hỏi liệu một mô hình dense hai encoder có thể học từ các cặp câu hỏi–passage để truy xuất tốt mà không cần objective tiền huấn luyện ICT riêng như một số hướng trước đó hay không. (DPR, §1.)

**Phân biệt:** DPR là nghiên cứu về bộ truy xuất; RAG dùng DPR làm retriever rồi tích hợp kết quả vào mô hình sinh.

## 2. RAG 2020: kiến trúc và luồng dữ liệu

RAG paper xây dựng hệ thống cụ thể để thí nghiệm:

1. **Kho tài liệu:** Wikipedia dump tháng 12/2018, chia thành các đoạn rời nhau 100 từ, khoảng 21 triệu passage.
2. **Lập chỉ mục:** mã hóa mỗi passage bằng document encoder; lập chỉ mục MIPS với FAISS và xấp xỉ HNSW.
3. **Truy vấn:** query encoder mã hóa input `x`; retriever tìm top-K passage `z` theo nội tích giữa vector query và passage.
4. **Sinh:** BART nhận input và passage làm điều kiện. Xác suất câu trả lời được tính qua các passage top-K, có trọng số retriever.

Trong bài, retriever khởi tạo từ DPR. Document encoder và chỉ mục được giữ cố định trong lúc fine-tune để tránh xây lại index liên tục; query encoder và BART được cập nhật. Vì vậy “end-to-end” ở đây không có nghĩa mọi thành phần của cả kho đều được cập nhật đồng thời. (RAG, Hình 1, §2.2–2.4, §3.)

## 3. RAG-Sequence và RAG-Token

Ký hiệu `x` là input, `y=(y₁,…,yₙ)` là chuỗi cần sinh, `z` là passage, `pη(z|x)` là trọng số retriever, và `pθ(yᵢ|x,z,y₍₁:ᵢ₋₁₎)` là xác suất token kế tiếp của generator. Tổng lấy trên tập top-K do retriever trả về.

### RAG-Sequence

Một passage tiềm ẩn được dùng cho toàn bộ chuỗi. Tính xác suất cả chuỗi dưới mỗi passage rồi mới cộng qua các passage:

```text
p_seq(y|x) ≈ Σ_z pη(z|x) pθ(y|x,z)
           = Σ_z pη(z|x) Π_i pθ(yᵢ|x,z,y₍₁:ᵢ₋₁₎)
```

### RAG-Token

Tại mỗi vị trí token, lấy tổng có trọng số qua passage rồi nhân xác suất các token:

```text
p_tok(y|x) ≈ Π_i Σ_z pη(z|x) pθ(yᵢ|x,z,y₍₁:ᵢ₋₁₎)
```

Khác biệt cốt lõi là thứ tự **tổng** và **tích**. Với RAG-Sequence, mỗi hạng tử trong tổng giả định một passage giải thích cả chuỗi. Với RAG-Token, phân phối ở từng vị trí có thể nhận đóng góp từ các passage khác nhau. Hai biểu thức do đó là hai phân phối khác nhau, không phải hai cách viết tương đương. (RAG, §2.1, các phương trình RAG-Sequence Model và RAG-Token Model.)

### Ví dụ tính tay

Ví dụ minh họa giả định, không phải số liệu trong paper: passage A/B có trọng số lần lượt 0,8/0,2. Xác suất token thứ nhất theo A/B là 0,8/0,1; token thứ hai là 0,2/0,9.

- Sequence: `0,8×0,8×0,2 + 0,2×0,1×0,9 = 0,146`.
- Token: `(0,8×0,8 + 0,2×0,1) × (0,8×0,2 + 0,2×0,9) = 0,2244`.

Hai kết quả khác nhau vì Sequence giữ passage cố định trong toàn chuỗi, còn Token marginalize passage riêng tại mỗi token. Các xác suất nhỏ này chỉ giúp nhìn thấy phép tính.

## 4. DPR: dual encoder và mục tiêu huấn luyện

### Mã hóa và chấm điểm

Hai encoder độc lập biến câu hỏi `q` và passage `p` thành vector:

```text
v_q = E_Q(q)       v_p = E_P(p)
score(q,p) = v_qᵀ v_p
```

Passage có thể được mã hóa và lập chỉ mục trước; lúc truy vấn chỉ cần mã hóa câu hỏi rồi tìm vector có nội tích cao. Đây là lợi thế về tốc độ ở kho lớn. Đổi lại, hai encoder không tương tác token-token giữa query và passage tại thời điểm xếp hạng. DPR dùng BERT hai nhánh và maximum inner product search (MIPS). (DPR, §3.1, Eq. (1).)

### Loss với passage dương và âm

Mỗi mẫu có câu hỏi `qᵢ`, passage đúng `pᵢ⁺` và các passage âm `pᵢⱼ⁻`. Loss softmax âm log xác suất gán cho passage đúng:

```text
Lᵢ = -log [ exp(score(qᵢ,pᵢ⁺)) /
            (exp(score(qᵢ,pᵢ⁺)) + Σⱼ exp(score(qᵢ,pᵢⱼ⁻))) ]
```

Loss không chỉ yêu cầu điểm passage đúng cao; nó đẩy passage đúng lên trên tập đối thủ cụ thể đã lấy làm negatives. Chọn negatives vì thế ảnh hưởng trực tiếp tín hiệu học. (DPR, §3.2, Eq. (2).)

### In-batch negatives và hard negatives

Nếu một batch có `B` cặp câu hỏi–passage đúng, tính ma trận điểm `S=Q Pᵀ` kích thước `B×B`. Các phần tử đường chéo là cặp dương; các passage dương còn lại trong batch làm negatives, tạo `B−1` negative cho mỗi câu hỏi mà không cần mã hóa passage mới. DPR còn thử hard negative lấy từ kết quả BM25 nhưng không chứa đáp án. (DPR, §3.2 và §5.2.)

Điều cần để ý là nhãn âm có thể không hoàn hảo: passage không được gán là đáp án chưa chắc thật sự vô ích, và một passage có thể chứa đáp án cho nhiều câu hỏi. Đây là rủi ro phương pháp cần kiểm tra khi thiết kế dữ liệu, không phải kết luận rằng mọi negative trong thí nghiệm DPR đều sai.

## 5. Đọc kết quả paper cho đúng

DPR báo top-20/top-100 passage retrieval accuracy trên một số bộ QA tiếng Anh; câu hỏi được tính thành công khi top-K có passage chứa câu trả lời. Tác giả báo DPR hơn BM25 trên phần lớn các bộ đánh giá của họ, nhưng kết quả phụ thuộc bộ dữ liệu; phần phân tích nêu SQuAD là trường hợp thuận lợi hơn cho lexical overlap. (DPR, §5.1, Table 2.)

RAG báo Exact Match cho tác vụ open-domain QA và các metric khác cho generation/classification; đây là đầu ra của toàn hệ thống gồm truy xuất và mô hình đọc/sinh. (RAG, §3.1, Table 1; §3.2, Table 2.) **Không so trực tiếp** top-K retrieval accuracy của DPR với EM của RAG: khác đơn vị đánh giá, bộ dữ liệu và pipeline.

Hai kết quả năm 2020 là bằng chứng trong setup của từng paper, không chứng minh dense luôn tốt hơn BM25 hoặc RAG luôn đúng. Paper RAG có ablation và kết quả theo tác vụ khác nhau; chẳng hạn ở FEVER, tác giả ghi nhận BM25 có lợi trong một số thiết lập. Kết luận dùng được cho đề tài này là phải phân tích theo nhóm câu hỏi, không chọn một retriever chỉ từ một con số tổng. (RAG, §4.5, Table 6.)

## 6. So với pipeline modular của repo

RAG 2020 huấn luyện một mô hình sinh với tài liệu tiềm ẩn và marginalization qua top-K. Pipeline thực nghiệm hiện đại thường tách các bước thành converter → chunker → embedding/index → retrieve → rerank → chọn context → LLM → đánh giá. Pipeline modular dễ thay từng thành phần để so sánh, nhưng không mặc định huấn luyện joint như paper Lewis et al.

Repo hiện có Document/Block/Chunk, parser TXT/Markdown, chunker cơ bản, validator dữ liệu và BM25 trên paragraph TXT. BM25 chưa nối vào Chunk; chưa có DPR encoder, embedding/index dense, reranker hoặc generator trong pipeline. Do đó **repo chưa cài RAG-Sequence, RAG-Token hay DPR**. Bài này giải thích paper gốc, không mô tả tính năng hiện có. (Đối chiếu bài học 01–05 và RV-03 trong `docs/RUI_RO.md`.)

## 7. Khi nào dùng và điểm yếu cần dự phòng

| Thành phần | Hợp khi | Rủi ro/giới hạn |
| --- | --- | --- |
| BM25 | Tên riêng, mã, số, thuật ngữ có trùng từ; cần baseline dễ giải thích | Bỏ lỡ paraphrase/đồng nghĩa; phân tích token tiếng Việt ảnh hưởng điểm |
| Dense dual encoder kiểu DPR | Có cặp query–passage phù hợp để huấn luyện; cần khớp ngữ nghĩa khác mặt chữ | Phụ thuộc chất lượng nhãn/negative, domain, encoder và index cùng phiên bản |
| RAG-Sequence | Muốn mô hình hóa một passage giải thích cả đáp án | Khó kết hợp nhiều passage trong một chuỗi; decoding theo xác suất toàn chuỗi phức tạp hơn |
| RAG-Token | Các phần câu trả lời có thể dựa vào passage khác nhau | Passage đóng góp có thể đổi giữa token; không đảm bảo nguồn trích dẫn ổn định ở cấp phát biểu |

### Độ phức tạp: nói rõ đơn vị và giả định

Gọi `M` là số passage trong corpus, `d` là số chiều embedding, `K` là số passage lấy, `B` là batch size, và `N` là số token đầu ra. Gọi `C_P(Lp)`/`C_Q(Lq)` là chi phí một lượt encoder passage/query với độ dài vào tương ứng. Ký hiệu này tránh gán một Big-O Transformer chung khi kiến trúc và sequence length chưa cố định.

| Công đoạn | Ước lượng/đếm phép toán | Giả định và điều chưa tính |
| --- | --- | --- |
| Mã hóa passage và lưu vector | Offline: `M × C_P(Lp)`; vector dense chiếm `O(Md)` số phần tử | Chưa tính tạo dữ liệu, padding, chỉ mục/metadata hay byte theo kiểu số. Với float32, vector thuần xấp xỉ `4Md` byte. Đổi document encoder thì passage vector/index phải cập nhật tương ứng. |
| Mã hóa query + dense exact scan | `C_Q(Lq) + O(Md)` cho điểm nội tích của một query; lấy top-K còn bước chọn thứ hạng | Giả định query vector đã mã hóa và scan hết M vector. Bounded heap thường chọn K phần tử trong `O(M log K)`; full sort là `O(M log M)`. Chi phí query encoder phụ thuộc model và độ dài query. |
| DPR in-batch negatives | `S=QPᵀ`: `O(B²d)` phép tính và `O(B²)` logits | Chỉ tính ma trận similarity; bỏ qua encode hai nhánh và backprop. Các passage dương đã mã hóa trong batch được tái dùng làm negatives, nhưng ma trận logits vẫn tăng bậc hai theo B. (DPR, §3.2.) |
| Dense ANN/HNSW | Không gán một Big-O truy vấn chung ở đây | Số node/cạnh thăm phụ thuộc cấu trúc, tham số và dữ liệu. FAISS mô tả `efSearch` là độ sâu tìm kiếm và ảnh hưởng trade-off tốc độ/độ chính xác; cần đo latency và ANN recall với cùng exact baseline. HNSW còn thêm bộ nhớ cho cạnh graph. |
| Generator với top-K passage | RAG-Token trộn phân phối passage ở từng bước đầu ra `N`; RAG-Sequence chạy tìm kiếm chuỗi theo passage và marginalize giả thuyết | Chi phí phụ thuộc `K`, `N`, context length, beam, generator, batching/cache. RAG paper nói Thorough Decoding có thể cần nhiều forward pass khi tập giả thuyết dài; Fast Decoding giảm lượt bằng xấp xỉ. Không có một Big-O wall-clock đúng cho mọi triển khai. (RAG, §2.5.) |

Đọc `O(Md)` không có nghĩa exact scan luôn chậm trong mọi corpus: `M`, `d`, phần cứng, batch và index quyết định điểm hòa vốn. HNSW đổi độ trễ và bộ nhớ lấy khả năng truy xuất gần đúng; cấu hình thực tế phải đo so với exact search, không suy từ nhãn “ANN”. Đây là phân tích độ phức tạp của phép toán retrieval/đọc paper, không phải benchmark của repo.

Một kết quả sai có thể đến từ nguồn không có đáp án, converter mất nội dung, chunk cắt mất ngữ cảnh, retrieval bỏ sót, xếp hạng thấp, hoặc generator dùng sai context. Phải tách các loại lỗi đó; “đã lấy được đoạn gần nhất” không chứng minh câu hỏi có thể trả lời.

## 8. Câu hỏi để học tiếp

1. Negative mining nào phù hợp khi pilot tiếng Việt nhỏ và nhãn passage còn thưa?
2. BM25, dense và hybrid khác nhau thế nào trên câu hỏi có mã/tên, paraphrase và nhiều bằng chứng khi dùng chung nguồn và metric?
3. ANN ảnh hưởng tốc độ và độ gần với exact top-K ra sao?
4. Làm sao phân biệt retriever thiếu bằng chứng với generator diễn giải sai bằng oracle context?
5. Nên bổ sung citation/evidence metric nào để kiểm tra passage hỗ trợ từng mệnh đề?

## Nguồn đã đọc

- Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020: [PDF chính thức](https://proceedings.neurips.cc/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf); Abstract, §1, §2.1–2.5, §3.1–3.2, §4.5, §6; Table 1, Table 2, Table 6.
- Karpukhin et al. (2020), *Dense Passage Retrieval for Open-Domain Question Answering*, EMNLP 2020: [PDF chính thức](https://aclanthology.org/2020.emnlp-main.550.pdf); §1–§5.2; Eq. (1), Eq. (2), Table 2.
- FAISS, [index types and HNSW parameters](https://github.com/facebookresearch/faiss/wiki/Faiss-indexes): exact Flat storage/search, HNSW memory, `M`, `efConstruction` và `efSearch`; truy cập 2026-11-15.

**Giới hạn:** đã đọc các phần nêu trên để học phương pháp; chưa tái hiện code/thí nghiệm, chưa rà soát mọi phụ lục, và không suy kết quả sang corpus tiếng Việt của repo.
