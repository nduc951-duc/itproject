# Tóm lược nghiên cứu: RAG ngoại tuyến cho an toàn thực phẩm

**Loại nội dung:** AI-assisted draft tiếng Việt từ trang đầu/abstract; chưa có người duyệt chuyên môn; không phải bản dịch hay toàn văn.

## Hệ thống được mô tả

Bài báo mô tả chatbot RAG ngoại tuyến để hỏi đáp về an toàn vệ sinh thực phẩm dựa trên văn bản pháp luật Việt Nam. Tóm tắt bài báo nêu Chroma làm vector store, Qwen2.5:7B-Instruct-Q4_0 làm LLM chạy cục bộ và BAAI/bge-small-en-v1.5 làm embedding; tác giả nói đã so sánh mô hình sinh này với DeepSeek-R1, Gemma3:1B và Mistral.

## Nhận xét phục vụ nghiên cứu

- Đây là một ca ứng dụng theo miền pháp luật/y tế công cộng, không phải bằng chứng rằng cấu hình trên tối ưu cho tiếng Việt nói chung.
- Việc chọn một embedding có hậu tố en là câu hỏi cần kiểm tra thêm bằng benchmark tiếng Việt; chỉ từ tên model chưa thể kết luận hiệu quả kém.
- Bài báo nói có đánh giá độ chính xác và vận hành ngoại tuyến, nhưng bản tóm lược hiện chưa audit chi tiết tập câu hỏi, cách gán nhãn, metric, độ bất định hay khả năng tái lập.
- Mọi kết quả được dẫn từ bài báo phải ghi là kết quả tác giả tự báo cáo, chưa tái lập trên corpus này.

## Nguồn

Hoang, D. V., & Nguyen, T. T. (2026). Development of an Offline RAG Chatbot for Answering Food Hygiene and Safety Questions Based on Vietnamese Legal Frameworks. Journal of Research, Innovation and Technologies, 5(1), 121–135. DOI: https://doi.org/10.56578/jorit050108. Bài báo nêu license CC BY 4.0; bản ghi này là tóm lược mới, dẫn nguồn và không chứa toàn văn.
