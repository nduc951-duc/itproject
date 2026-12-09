# Báo cáo 14 — Đánh giá câu trả lời, citations và abstention trong RAG

**Ngày:** 17/11/2026  
**Mốc:** M22  
**Trạng thái:** tổng hợp phương pháp và protocol; chưa chạy generation benchmark

## Kết luận phương pháp

Không có một “accuracy” duy nhất cho RAG. Cần tách correctness, completeness, faithfulness với context, relevance, citation quality và refusal khi corpus không đủ evidence. Đặc biệt, câu trả lời đúng theo kiến thức nền không đồng nghĩa nó được grounded; citation trỏ đúng tài liệu không đủ chứng minh đúng đoạn hỗ trợ hay nguồn thực sự đã được dùng trong lúc sinh.

## Bộ đánh giá đề xuất

| Chiều | Cách đo | Rủi ro nếu bỏ qua |
|---|---|---|
| Correctness | đối chiếu facts với answer chuẩn/người duyệt | plausible nhưng sai vẫn có vẻ trôi chảy |
| Completeness | recall trên required facts/qualifiers | trả một phần, bỏ điều kiện/phạm vi |
| Faithfulness | claim support/contradiction/unsupported so với context thực tế đưa vào | câu đúng ngoài context bị nhầm là grounded |
| Citation precision/coverage | claim-citation pairs; citation hỗ trợ đúng đoạn và đủ claims cần nguồn | citation trang trí hoặc claim quan trọng không được dẫn |
| Answer relevance | rubric query–answer neo ví dụ | câu grounded nhưng không trả câu hỏi |
| Abstention | confusion matrix answerable vs unanswerable, false refusal và unsupported-answer rate | hoặc từ chối quá nhiều hoặc bịa khi thiếu nguồn |
| Cost | latency/token/cost theo arm | chất lượng tăng nhưng không khả thi vận hành |

Dùng atomic claims và required facts làm đơn vị. Pair precision = unique supported claim-citation pairs / unique assessed pairs; duplicate links bị dedupe. Claim coverage = source-required claims có ít nhất một evidence set đủ / tổng source-required claims checkable; AND áp dụng trong nhóm nguồn jointly necessary, OR giữa các nhóm thay thế. Ví dụ: claim cần A AND B mà chỉ cite A có pair precision 1/1 nhưng coverage 0/1; cite A+B đủ cả hai thì 2/2 và coverage 1/1. Pair precision chấm từng link theo thành phần claim mà citation được gán hỗ trợ; không yêu cầu từng pair chứng minh một claim tổng hợp trọn vẹn. Claim coverage mới đòi đủ AND-set hoặc một OR alternative đầy đủ. Citation correctness cần đúng đoạn, không chỉ đúng tài liệu.

Metric mẫu số 0 để `null`, báo eligible/excluded counts; không chấm refusal/empty answer là hoàn hảo theo claim metrics. Câu answerable bị từ chối có completeness/correctness 0 và false refusal; unanswerable refusal đi vào confusion matrix, còn faithfulness/citation metrics null nếu không có claims/citations. Báo answer coverage/refusal rate cùng metric conditional. Chốt micro = pooled numerators/denominators và macro = mean per eligible query; report cả hai, eligible N, subgroup counts và CIs theo query. Required-fact completeness tính trên answerable có required facts; claim/citation metrics tính trên câu trả lời có denominator hợp lệ. Tránh gộp metric thành một điểm tổng thiếu trọng số/mục đích định trước.

## Thí nghiệm chẩn đoán

Trên cùng query, generator, prompt, decode, output/context budget, so:

1. **No-context:** đo khả năng parametric baseline.
2. **Retrieved-context:** pipeline RAG thực tế.
3. **Oracle-context:** evidence gold được duyệt, đo trần generation có context phù hợp.
4. **Context ablations:** nhiễu/thiếu/mâu thuẫn để chẩn đoán độ nhạy; không lẫn với benchmark tự nhiên.

Đo paired differences trên cùng câu; report correctness, completeness, faithfulness, citations, refusal và cost riêng. Oracle cao + retrieved thấp gợi ý retrieval/selection; cả hai thấp gợi ý generation/prompt/task, nhưng cần giữ controls trước khi quy nguyên nhân.

## Kiểm soát chất lượng judge

Human rubric có ví dụ; blind system arm; hai người gán nhãn cho tập con và adjudicate; báo agreement và confusion. LLM judge chỉ là proxy cho tới khi calibration trên human-labeled slice, cố định phiên bản/prompt, đo bias theo thứ tự/model và báo lỗi theo nhóm. Automated metrics như RAGAS/ARES hỗ trợ chẩn đoán, không tự thay gold labels.

## Benchmark và phát hiện trong tài liệu tham khảo

- ARES tách context relevance, answer faithfulness và answer relevance; dùng human annotations/PPI để định lượng điểm và bất định trong thiết lập nghiên cứu của họ.
- RAGTruth có gần 18 nghìn câu trả lời RAG được gán nhãn trường hợp và span hallucination, cho thấy cần xem lỗi ở claim/span chứ không chỉ một điểm câu.
- GaRAGe có 2.366 câu hỏi, hơn 35 nghìn passage được annotate; paper ghi nhận mô hình có thể over-summarize, không grounded đủ và từ chối kém khi thiếu grounding. Đây là kết quả benchmark của paper, không phải dự đoán số liệu cho đề tài.
- Bài citation attribution phân biệt citation correctness với citation faithfulness: citation có thể đúng với câu nhưng được gắn hậu nghiệm, không phản ánh nguồn model đã dựa vào.
- Long-form QA 2025 thấy hiệu năng trong thiết lập paper tăng tới khoảng 15 snippets rồi bão hòa/giảm; không lấy 15 làm context tối ưu chung.

## Trạng thái dự án

Chưa gọi generator/API, chưa calibrate judge, chưa tạo answer scores. 40 câu hỏi/passage qrels vẫn là draft; không human-approved. Vì vậy chưa có kết luận chất lượng RAG. AC-E01/E03, AC-M06 còn mở. Cần nhãn người duyệt, answerability/qrels, corpus/version đã audit, model/budget/protocol khóa, và tách dev/test trước khi chạy kết luận. Không thay đổi UI.

## Nguồn

- [ARES, NAACL 2024](https://aclanthology.org/2024.naacl-long.20/)
- [RAGAS](https://arxiv.org/abs/2309.15217)
- [RAGTruth, ACL 2024](https://aclanthology.org/2024.acl-long.585/)
- [Correctness is not Faithfulness in RAG Attributions](https://arxiv.org/abs/2412.18004)
- [GaRAGe, Findings ACL 2025](https://aclanthology.org/2025.findings-acl.875/)
- [Context Size and Model Choice, Findings NAACL 2025](https://aclanthology.org/2025.findings-naacl.375/)
- [Generate but Verify, IJCNLP-AACL 2025](https://aclanthology.org/2025.ijcnlp-long.56/)

## Đo console trên chính sách ngày 07/12/2026

Máy RTX 5050 Laptop, cùng nguồn và phiên bản phần mềm với phép đo trong report/06. Dùng chỉ mục console mặc định đã tạo cho manifest hiện hành, model còn nóng. Lần lượt lấy nguyên văn các câu dev 08, 09, 11, 15, 20, 23, lặp lại ba vòng. Mỗi lần khởi chạy `Chay-RAG.cmd --chat-model qwen2.5:3b`, truyền câu hỏi, xuống dòng, rồi /thoat. Dùng time.perf_counter từ trước khi tạo tiến trình đến lúc tiến trình trả mã 0. Bao gồm overhead khởi động. Thống kê dùng nearest rank, n=18, p50=1,826 s, p95=2,330 s.

<details><summary>Thời gian và nguyên văn 18 lượt</summary>

```json
[{"id":"store-dev-08","repeat":1,"elapsed_s":2.330141199985519,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐể lập hóa đơn cho đơn hàng vật liệu với tổng giá trị là 1,4 triệu đồng, bạn cần liên hệ trực tiếp với cửa hàng Gia Định. Bạn cần cung cấp thông tin về loại vật liệu, số lượng cần mua và địa chỉ nhận hàng. Cửa hàng sẽ xác nhận số tiền hàng và báo phí giao cho đơn đó. Giá giao hàng dự kiến cho đơn lớn là 50.000-100.000 đồng, nhưng số tiền giao cụ thể sẽ được xác nhận khi lập hóa đơn.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-09","repeat":1,"elapsed_s":1.820477100001881,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐơn vật liệu giá trị khoảng một triệu đồng, phí giao dự kiến là 50.000–100.000 đồng mỗi đơn. Số tiền cụ thể sẽ được xác nhận khi lập hóa đơn. Khách cần liên hệ với cửa hàng để cửa hàng xác nhận số tiền giao cụ thể. [S1]\n[S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Đơn vật liệu giá trị lớn, hóa đơn và phí giao\n\nBạn hỏi: "},{"id":"store-dev-11","repeat":1,"elapsed_s":2.1321519000048283,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nTheo chính sách mua hàng của Cửa hàng Gia Định [S1], khi nhận hàng thấy bóng đèn bị vỡ, khách cần ghi số lượng bị vỡ trên phiếu giao hàng và chụp ảnh sản phẩm bị vỡ. Cửa hàng sẽ đối chiếu phiếu với ảnh, giao bù đúng số lượng đã xác nhận và chịu phí giao bù. Bạn cần ghi nhớ số lượng bị vỡ và chụp ảnh để chứng minh trường hợp của mình.\n[S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Hàng hư hỏng khi nhận\n\nBạn hỏi: "},{"id":"store-dev-15","repeat":1,"elapsed_s":2.287901799980318,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐể có đủ điều kiện đổi, bạn cần đáp ứng các yêu cầu sau:\n\n- Khách chọn nhầm màu keo silicone hoặc khổ băng keo có thể yêu cầu đổi trong vòng 7 ngày kể từ khi nhận hàng.\n- Khổ băng keo phải còn nguyên bao và chưa sử dụng.\n\nTài liệu cung cấp thông tin về chính sách đổi hàng khi khách chọn nhầm. Bạn đã đáp ứng điều kiện về thời gian (đã nhận hàng) và trạng thái hàng hóa (chưa sử dụng). Vì vậy, bạn có đủ điều kiện để yêu cầu đổi.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-20","repeat":1,"elapsed_s":1.4665328999981284,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nKhông đủ thông tin trong tài liệu được cung cấp để trả lời câu hỏi về giá của một bóng đèn âm trần.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-23","repeat":1,"elapsed_s":1.7084313000086695,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nTài liệu cung cấp thông tin về các chính sách mua hàng nhưng không nêu rõ thời gian cụ thể cửa hàng xuất hóa đơn điện tử. Vì vậy, không đủ thông tin trong tài liệu để trả lời câu hỏi này.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-08","repeat":2,"elapsed_s":1.8515728000202216,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐể lập hóa đơn cho đơn hàng vật liệu với tổng giá trị là 1,4 triệu đồng, bạn cần liên hệ trực tiếp với cửa hàng Gia Định. Bạn cần cung cấp thông tin về loại vật liệu, số lượng cần mua và địa chỉ nhận hàng để cửa hàng xác nhận và báo phí giao cho đơn đó. \n\n[Tài liệu cung cấp] [S1]\n[S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Đơn vật liệu giá trị lớn, hóa đơn và phí giao\n\nBạn hỏi: "},{"id":"store-dev-09","repeat":2,"elapsed_s":1.8264955000195187,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐơn vật liệu giá trị khoảng một triệu đồng, theo chính sách mua hàng của Cửa hàng Gia Định, phí giao dự kiến là 50.000–100.000 đồng mỗi đơn. Số tiền cụ thể sẽ được xác nhận khi lập hóa đơn. Khách cần liên hệ với cửa hàng để cửa hàng xác nhận số tiền giao cụ thể.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-11","repeat":2,"elapsed_s":1.967152500001248,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nTheo chính sách mua hàng của Cửa hàng Gia Định [S1], khi nhận hàng thấy bóng đèn bị vỡ, khách cần ghi số lượng bị vỡ trên phiếu giao hàng và chụp ảnh sản phẩm bị vỡ. Cửa hàng sẽ đối chiếu phiếu với ảnh, giao bù đúng số lượng đã xác nhận và chịu phí giao bù. Bạn cần ghi nhớ số lượng bị vỡ và chụp ảnh để chứng minh trường hợp của mình.\n[S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Hàng hư hỏng khi nhận\n\nBạn hỏi: "},{"id":"store-dev-15","repeat":2,"elapsed_s":2.066734899999574,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐể có đủ điều kiện đổi, bạn cần đáp ứng các yêu cầu sau:\n\n- Khách chọn nhầm màu keo silicone hoặc khổ băng keo có thể yêu cầu đổi trong vòng 7 ngày kể từ khi nhận hàng.\n- Khổ băng keo phải còn nguyên bao và chưa sử dụng.\n\nTài liệu cung cấp thông tin về chính sách đổi hàng khi khách chọn nhầm. Bạn đã đáp ứng điều kiện về thời gian (đã nhận hàng) và trạng thái hàng hóa (chưa sử dụng).\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-20","repeat":2,"elapsed_s":1.2873210000107065,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nKhông đủ thông tin trong tài liệu được cung cấp để trả lời câu hỏi về giá của một bóng đèn âm trần.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-23","repeat":2,"elapsed_s":1.5863939999835566,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nTài liệu cung cấp thông tin về các chính sách mua hàng nhưng không nêu rõ thời gian cụ thể cửa hàng xuất hóa đơn điện tử. Vì vậy, không đủ thông tin trong tài liệu để trả lời câu hỏi này.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-08","repeat":3,"elapsed_s":1.7220845999836456,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐể lập hóa đơn cho đơn hàng vật liệu với tổng giá trị là 1,4 triệu đồng, bạn cần liên hệ trực tiếp với cửa hàng Gia Định. Bạn cần cung cấp thông tin về loại vật liệu, số lượng cần mua và địa chỉ nhận hàng để cửa hàng xác nhận và báo phí giao cho đơn đó. \n\n[Tài liệu cung cấp] [S1]\n[S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Đơn vật liệu giá trị lớn, hóa đơn và phí giao\n\nBạn hỏi: "},{"id":"store-dev-09","repeat":3,"elapsed_s":1.9602351999783423,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐơn vật liệu giá trị khoảng một triệu đồng, theo chính sách mua hàng của Cửa hàng Gia Định, phí giao dự kiến là 50.000–100.000 đồng mỗi đơn. Số tiền cụ thể sẽ được xác nhận khi lập hóa đơn. Khách cần liên hệ với cửa hàng để cửa hàng xác nhận số tiền giao cụ thể.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-11","repeat":3,"elapsed_s":1.8911244999908376,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nTheo chính sách mua hàng của Cửa hàng Gia Định [S1], khi nhận hàng thấy bóng đèn bị vỡ, khách cần ghi số lượng bị vỡ trên phiếu giao hàng và chụp ảnh sản phẩm bị vỡ. Cửa hàng sẽ đối chiếu phiếu với ảnh, giao bù đúng số lượng đã xác nhận và chịu phí giao bù. Bạn cần ghi nhớ số lượng bị vỡ và chụp ảnh để chứng minh trường hợp của mình.\n[S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Hàng hư hỏng khi nhận\n\nBạn hỏi: "},{"id":"store-dev-15","repeat":3,"elapsed_s":1.9755383000010625,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nĐể có đủ điều kiện đổi, bạn cần đáp ứng các yêu cầu sau:\n\n- Khách chọn nhầm màu keo silicone hoặc khổ băng keo có thể yêu cầu đổi trong vòng 7 ngày kể từ khi nhận hàng.\n- Khổ băng keo phải còn nguyên bao và chưa sử dụng.\n\nTài liệu cung cấp thông tin về chính sách đổi hàng khi khách chọn nhầm. Bạn đã đáp ứng điều kiện về thời gian (đã nhận hàng) và trạng thái hàng hóa (chưa sử dụng).\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-20","repeat":3,"elapsed_s":1.5477049999753945,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nKhông đủ thông tin trong tài liệu được cung cấp để trả lời câu hỏi về giá của một bóng đèn âm trần.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "},{"id":"store-dev-23","repeat":3,"elapsed_s":1.6389219000120647,"stdout":"Tài liệu: chinh-sach-mua-hang.md\nModel trả lời: qwen2.5:3b\nNhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.\n\nBạn hỏi: Đang tra tài liệu và chờ Ollama…\nTài liệu cung cấp thông tin về các chính sách mua hàng nhưng không nêu rõ thời gian cụ thể cửa hàng xuất hóa đơn điện tử. Vì vậy, không đủ thông tin trong tài liệu để trả lời câu hỏi này.\nPhản hồi không kèm trích dẫn.\n\nBạn hỏi: "}]
```

</details>

Kiểm tra /nguon S1 riêng trước các lượt đo:

```text
2.978 s
Tài liệu: chinh-sach-mua-hang.md

Model trả lời: qwen2.5:3b

Nhập câu hỏi. /nguon S1 xem đoạn nguồn. /thoat kết thúc.



Bạn hỏi: Đang tra tài liệu và chờ Ollama…

Đơn vật liệu giá trị khoảng một triệu đồng thì phí giao dự kiến là 50.000–100.000 đồng. Đây là mức phí giao dự kiến cho đơn lớn, áp dụng cho đơn hàng có tổng tiền hàng từ 1.000.000 đồng trở lên. [S1], [S2]

[S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Đơn vật liệu giá trị lớn, hóa đơn và phí giao

[S2] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Đơn vật liệu giá trị lớn, hóa đơn và phí giao



Bạn hỏi: [S1] chinh-sach-mua-hang.md — Chính sách mua hàng của Cửa hàng Gia Định > Đơn vật liệu giá trị lớn, hóa đơn và phí giao

Chunk chk_593bc0a8cbb4dfc1 | hạng 1

Ký tự [1469, 1657)

Phí giao dự kiến cho đơn lớn là 50.000–100.000 đồng mỗi đơn. Cửa hàng xác nhận số tiền giao cụ thể khi lập hóa đơn. Với đơn dưới mức tham khảo trên, khách liên hệ cửa hàng để hỏi phí giao.



Bạn hỏi:
```
