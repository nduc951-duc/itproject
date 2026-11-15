# Bài 04 — BM25 và vì sao tìm đúng file chưa đủ?

## Mốc này thêm gì?

Console đã có một baseline truy xuất từ khóa BM25 và bộ số đo dựa trên bằng chứng gốc. Không cần embedding/LLM/API để chạy. Mục đích là hiểu và kiểm tra phép đo trước khi so phương pháp.

Đơn vị truy xuất hiện tại là paragraph trong TXT cố định, kể cả tiêu đề riêng. Đây là baseline mới giữ vị trí nguồn trực tiếp, không phải kết quả so nhiều thuật toán chunking. Một paragraph có thể dài; chưa có giới hạn token/context.

## BM25 hoạt động thế nào?

Câu hỏi và paragraph được chuẩn hóa NFC, chuyển casefold và tách các nhóm ký tự Unicode bằng regex. Với tiếng Việt, đây thường là âm tiết, chưa phải tách từ nhiều âm tiết. Giữ dấu, không bỏ stopword, không stemming.

Điểm cộng theo từng term khác nhau xuất hiện trong câu hỏi:

    IDF(t) = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))

    score(q, d) = SUM IDF(t) *
        tf(t,d) * (k1 + 1) /
        (tf(t,d) + k1 * (1 - b + b * len(d)/avglen))

- N là số paragraph trong index, không phải số file.
- df(t): số paragraph có term t.
- tf(t,d): số lần t xuất hiện trong paragraph d.
- len(d)/avglen: chiều dài paragraph so với trung bình.
- k1 điều khiển mức bão hòa tần suất; b điều khiển chuẩn hóa chiều dài.
- Từ hiếm có trọng số lớn hơn; lặp term trong paragraph có lợi ích giảm dần.
- Term lặp trong câu hỏi chỉ tính một lần trong baseline này.

Biến thể IDF dương được đối chiếu với tài liệu chính thức BM25Similarity của Apache Lucene. Đây là cài đặt giáo dục riêng, không tuyên bố điểm số bit-for-bit giống Lucene (analyzer và length norms khác). Nguồn: https://lucene.apache.org/core/9_12_3/core/org/apache/lucene/search/similarities/BM25Similarity.html

Code: rag_study/retrieval.py. Có test tính tay điểm trên corpus 3 paragraph để kiểm tra công thức.

## Hai mức “tìm đúng”

1. Đúng tài liệu nguồn: một kết quả đến từ file có bằng chứng.
2. Đủ bằng chứng: top-k thực sự phủ hết đoạn quote cần cho đáp án.

Nếu quote ở đầu file nhưng retriever trả về đoạn cuối file, mức 1 đúng nhưng mức 2 sai.

Các metric hiện có:
- evidence_recall: tỷ lệ neo được phủ đầy đủ; lấy tốt nhất trong các tập thay thế.
- all_evidence_success: 1 nếu có ít nhất một tập bằng chứng được lấy đủ.
- source_document_recall: tỷ lệ file nguồn được lấy, chỉ là thước đo phụ.
- source_document_rr: nghịch đảo thứ hạng paragraph đầu tiên đến từ một file liên quan. Đây là proxy theo nguồn; KHÔNG phải MRR của paragraph đã được gán nhãn relevance.

Tất cả áp dụng ở top-k. Kết quả summary ghi k riêng. Chưa có nDCG vì chưa có qrels relevance phân cấp ở cấp paragraph để tính đúng nghĩa.

## Phủ một neo bằng nhiều đoạn

Neo cần ký tự [0, 10):
- Lấy [0, 5) và [5, 10) cùng nguồn: đủ.
- Lấy [0, 4) và [5, 10): thiếu khoảng [4, 5), chưa đủ.
- Lặp [0, 5) hai lần: vẫn thiếu nửa còn lại.
- Lấy [0, 10) nhưng từ nguồn khác: không có bằng chứng hợp lệ.

Metric dùng hợp các khoảng nguồn, không dùng số lần xuất hiện của chunk để tăng điểm.

## Câu không có đáp án

Không có ground truth relevance để chia Recall cho loại câu này. Vì vậy các metric relevance là null và không tham gia macro trung bình.

BM25 vẫn có thể trả về đoạn cùng từ khóa cho câu ngoài phạm vi. “Có kết quả tìm kiếm” không đồng nghĩa có bằng chứng trả lời. Mốc này chưa có generator hoặc bộ phát hiện answerability nên chưa chấm từ chối đúng/sai.

## Lượt thử hiện tại

Đã chạy 1 cấu hình cố định: k=5, k1=1.2, b=0.75 trên 24 câu dev:
- 22 câu có đáp án nháp, 2 câu không có đáp án.
- Không chạy 16 câu test.
- Chưa tối ưu tham số và chưa so model.
- Cả 40 nhãn vẫn draft; điểm chỉ dùng kiểm tra đường đi và phép đo.

Xem report/02-bm25-baseline.md để đọc số thật và các trường hợp lỗi. Không gọi các số đó là độ chính xác RAG.

## Tự chạy

Tìm một câu, chưa cần nhãn:

    .\.venv\Scripts\python.exe -X utf8 -m rag_study search-bm25 "Học tăng cường cân bằng khám phá và khai thác như thế nào?" --corpus data/corpus/pilot-v1 --k 3

Chạy lại preview, chọn thư mục run mới để không ghi đè:

    .\.venv\Scripts\python.exe -X utf8 -m rag_study evaluate-bm25 data/evaluation/pilot-v1.questions.jsonl --corpus data/corpus/pilot-v1 --output-dir runs/bm25-dev-preview-02 --split dev --k 5 --allow-draft

Mỗi run lưu manifest.json, questions.jsonl (chỉ split đã chọn), predictions.jsonl và summary.json. Manifest giữ checksum dữ liệu, công thức, tokenizer, tham số và môi trường. Các thời gian hiện tại chỉ là chẩn đoán một lần chạy, chưa phải benchmark latency.

Không dùng --allow-draft thì câu chưa duyệt bị chặn. Không cho preview draft trên test.

## Bạn cần giải thích được

1. Tại sao df tính trên paragraph trong baseline này?
2. Tại sao không gọi regex tokenizer là tách từ tiếng Việt?
3. Tại sao tìm đúng nguồn chưa đủ trả lời?
4. Tại sao hai chunk trùng không tăng recall bằng chứng?
5. Tại sao không đưa câu ngoài phạm vi vào mẫu số Recall bằng 0 hoặc 1?