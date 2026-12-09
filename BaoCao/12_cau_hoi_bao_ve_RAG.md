# 12 câu hỏi bảo vệ đề tài RAG trong hỏi đáp chính sách mua hàng

Ví dụ xuyên suốt là Q09. Khách hỏi đơn vật liệu khoảng một triệu đồng thì phí giao dự kiến bao nhiêu và khi nào biết số tiền cụ thể. Câu trả lời phải nêu được cả khoảng 50.000–100.000 đồng mỗi đơn và thời điểm cửa hàng xác nhận phí khi lập hóa đơn.

## 1. Vì sao chọn RAG, và hệ thống làm gì khi nhận Q09?

Quy định có thể thay đổi. Lưu chính sách bên ngoài mô hình giúp thay tài liệu, lập lại chỉ mục và kiểm tra điều khoản mà câu trả lời sử dụng. Khi chuẩn bị, chương trình chia chính sách thành đoạn và giữ vị trí nguồn. Khi nhận Q09, nó tìm các đoạn liên quan, đặt mã nguồn trước từng đoạn rồi đưa tài liệu cùng câu hỏi vào mô hình sinh. Người đọc có thể mở nguồn để kiểm tra từng ý. Với kho ngắn này, đưa toàn văn cũng khả thi; đề tài chọn RAG để đo riêng khâu tìm và khâu dùng căn cứ.

## 2. Tài liệu, khối và đoạn khác nhau thế nào?

Tài liệu là toàn văn chính sách. Một khối có thể là tiêu đề hoặc đoạn văn trong tài liệu. Đoạn dùng để tìm kiếm được tạo từ nội dung các khối theo giới hạn token. Tiêu đề “Đơn vật liệu giá trị lớn, hóa đơn và phí giao” giúp định vị chủ đề; số tiền và điều kiện áp dụng nằm trong phần văn bản bên dưới.

## 3. Truy ngược Q09 về nguồn như thế nào?

Ba neo ký tự [1209, 1327), [1469, 1529) và [1530, 1584) lần lượt xác định điều kiện đơn lớn, khoảng phí và lúc xác nhận phí. Trong phiên console đã lưu, lệnh `/nguon S1` mở cả khối [1469, 1657), bao gồm hai câu về phí và hướng dẫn cho đơn nhỏ. Mã [S1] được gán theo từng lượt; muốn kiểm tra một trích dẫn phải mở nguồn của đúng lượt đó. [Bản ghi console](../report/14-danh-gia-generation-faithfulness.md)

## 4. Vì sao dùng Markdown? Nếu nhận bảng giá PDF thì sao?

Chính sách giả định đã có tiêu đề và các đoạn văn rõ ràng. Với Markdown, có thể giữ nguyên câu và vị trí ký tự để đối chiếu. Nếu mở rộng sang PDF quét, cần nhận dạng chữ rồi kiểm tra thứ tự đọc và liên kết giữa tên hàng, giá và đơn vị. Đọc đúng từng số nhưng ghép giá của hàng bên cạnh vẫn cho đáp án sai.

## 5. Chia đoạn ảnh hưởng gì đến câu trả lời?

Nếu cắt ngay sau câu nêu khoảng phí, đoạn đầu có thể thiếu thời điểm chốt phí. Để so cửa sổ cố định, chia theo đoạn văn, theo cấu trúc và ghép câu, dự án giữ nguyên bộ câu hỏi rồi đếm số câu mà đoạn hạng đầu chứa đủ mọi neo. Điểm này đo chất lượng tìm nguồn, còn việc mô hình có dùng đúng nguồn được chấm ở bước sinh.

## 6. Vì sao chọn cửa sổ 512 token và phần chồng lấn bằng 0?

Với BM25, cả 256/0 và 512/0 đều tìm đủ căn cứ ở hạng đầu cho 19/19 câu có đáp án. Tiêu chí phụ là tổng số token: 512/0 cho hai đoạn, tổng 936 token; 256/0 cho bốn đoạn, tổng 944 token. Khi tăng phần chồng lấn của cửa sổ 256 lên 38 token, số câu đủ căn cứ ở hạng đầu giảm xuống 16/19. Kết quả này áp dụng cho chính sách và tập phát triển đã đo. Hai đoạn là số đoạn của cấu hình thí nghiệm 512/0; console tạo chỉ mục riêng. [Bản ghi chia đoạn](../report/06-so-sanh-chunking-va-thiet-ke-danh-gia.md)

## 7. E5 và BGE-M3 đóng vai trò gì?

Bộ tách E5 đếm độ dài đoạn, kể cả tiền tố và token đặc biệt. BGE-M3 mã hóa câu hỏi và đoạn văn thành vector để so bằng cosine. Ở Q09, đoạn phí đạt 0,596 và đoạn còn lại đạt 0,557. Điểm đo độ gần về cách biểu diễn; muốn biết đoạn có đủ cả hai điều kiện, vẫn phải đối chiếu nội dung.

## 8. Vì sao dùng SQLite và so trực tiếp các vector?

Mỗi bản ghi nối mã đoạn với văn bản, vị trí nguồn và vector. Với hai đoạn của phép đo, có thể so câu hỏi với từng vector và xem lại đầy đủ thứ hạng. Khi kho lớn hơn, HNSW hoặc IVF là hướng giảm chi phí tìm kiếm. Muốn quyết định có chuyển hay không, cần đo độ trễ và số câu còn lấy đủ căn cứ so với cách duyệt toàn bộ.

## 9. BM25, dense và hybrid khác nhau ở Q09 và Q10 ra sao?

BM25 xét từ trùng, độ hiếm, tần suất trong đoạn và độ dài đoạn. Dense xếp theo cosine. Hybrid cộng nghịch đảo thứ hạng từ hai danh sách. Với Q09, cả hai nhánh đều đưa đoạn phí lên đầu, cho điểm RRF 1/61 + 1/61. Với Q10 về đơn băng keo 200.000 đồng, hai nhánh cho thứ tự ngược nhau. Hai đoạn cùng nhận 1/61 + 1/62. Mã xếp mã đoạn tăng dần khi hòa, khiến đoạn đủ căn cứ đứng thứ hai. Đây là câu giải thích chênh lệch 19/19 và 18/19 ở hạng đầu. [Quy tắc xếp hạng](../rag_study/rag_retrieval.py)

## 10. Khi nào nên thử bộ xếp hạng lại?

Nếu đoạn đúng thường xuất hiện trong danh sách ứng viên nhưng ít lên đầu, có thể thử mô hình đọc đồng thời câu hỏi và từng đoạn để xếp lại thứ tự. Cần so trên cùng danh sách ứng viên, ghi số câu tìm đủ nguồn ở hạng đầu và độ trễ tăng thêm. Q10 là ví dụ để đặt giả thuyết. Đề tài chưa có phép đo chứng minh bộ xếp hạng lại giải quyết được ca này.

## 11. Có dẫn nguồn thì câu trả lời đã đúng chưa?

Ở Q09, hai đoạn BM25 giúp Qwen2.5 3B nêu đúng khoảng phí và lúc chốt phí nhưng mô hình bỏ mã trích dẫn. Khi cấp trực tiếp các câu căn cứ, mô hình dẫn [S2] cho khoản phí và [S3] cho thời điểm xác nhận. Ngược lại, ở Q11 về bóng đèn vỡ, mô hình có đúng câu căn cứ mà vẫn giải thích sai lý do miễn phí. Cần kiểm tra cả kết luận, điều kiện áp dụng và câu được dẫn. [Luồng sinh của console](../rag_study/rag_answer.py)

## 12. Ai chấm và có thể kết luận đến đâu?

Sáu câu hỏi chạy ở ba chế độ ngữ cảnh cho 18 phản hồi. Trợ lý AI chấm sơ bộ. Tác giả đã đối chiếu cả 18 phản hồi với chính sách và đồng ý với toàn bộ kết quả sơ bộ. Trên bốn câu có đáp án, số câu trả lời đúng và đủ lần lượt là 0/4 khi để trống tài liệu, 2/4 với hai đoạn BM25 và 3/4 với câu căn cứ chuẩn. Hai câu ngoài phạm vi được xét riêng. Vì kho chỉ có một chính sách giả định và cấu hình được chọn trên tập phát triển, kết quả chưa đại diện cho khách hàng hay cửa hàng khác.
