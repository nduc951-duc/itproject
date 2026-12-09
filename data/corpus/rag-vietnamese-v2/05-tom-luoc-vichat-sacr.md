# Tóm lược nghiên cứu: SACR và ViCH-QA

**Loại nội dung:** AI-assisted draft; nguồn chỉ gồm metadata và abstract; chưa có người duyệt chuyên môn. Không phải bản dịch hay toàn văn bài báo.


## Bài toán và phương pháp được báo cáo

Bài báo nghiên cứu truy hồi trên kho di sản văn hóa phi vật thể Việt Nam. Nhóm tác giả nêu rằng chia chunk cố định có thể làm mất bối cảnh chủ đề, thời gian và địa lý. Họ đề xuất Summary-Augmented Contextual Retrieval (SACR): tóm tắt tài liệu một lần rồi ghép tóm tắt vào các chunk trước khi lập chỉ mục, thay vì gọi mô hình để bổ sung ngữ cảnh cho từng chunk.

Bài báo giới thiệu ViCH-QA gồm 4.719 cặp hỏi đáp được chuyên gia xác nhận trên 159 tài liệu và 18 chủ đề di sản miền Nam Việt Nam. Các cấu hình lexical, dense và hybrid được so sánh với hai bộ tách từ tiếng Việt và cấu hình không tách từ. Tác giả báo cáo NDCG@10 tăng trong cả sáu cấu hình ghép cặp; mức tăng lớn nhất được nêu là +0,0394 cho BM25 chưa rerank, đạt 0,8840. Cùng lúc, Hit@10 giảm nhẹ, cho thấy độ tập trung ở đầu danh sách có thể đổi lấy độ bao phủ. Tác giả cũng báo cáo cấu hình tạo sinh tốt nhất đạt token-F1 0,5560 với SACR, reranking và few-shot prompting.

## Cách dùng trong đề tài

- Dùng như một ví dụ nghiên cứu về việc giữ ngữ cảnh cho chunk và trade-off giữa xếp hạng đầu bảng với recall.
- Không coi số liệu trên là kết quả của đề tài; chúng là số liệu tác giả tự báo cáo trong abstract/trang bài báo.
- Chưa tải hay sử dụng ViCH-QA; quyền truy cập và license của benchmark chưa được kiểm tra độc lập.
- Chưa đọc toàn văn phương pháp/phụ lục và chưa tái lập kết quả. Không suy ra SACR tốt hơn cho mọi corpus tiếng Việt.

## Nguồn

Tran, M. T., Tran, Q. K., Nguyen, T. N., & Do, T. N. (2026). Vichat: summary-augmented contextual retrieval for Vietnamese intangible cultural heritage question answering. CTU Journal of Innovation and Sustainable Development, 18(Special issue: ISDS), 78–88. DOI: https://doi.org/10.22144/ctujoisd.2026.056. Bài báo công bố theo CC BY-NC 4.0; bản ghi này là tóm lược mới, dẫn nguồn và không chứa toàn văn.
