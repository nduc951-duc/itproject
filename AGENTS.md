# Quy tắc làm việc cho repo nghiên cứu RAG

Người dùng yêu cầu làm tuần tự để hiểu và theo kịp, không sửa UI ứng dụng cũ.

- Đọc TIEN_DO.md và docs/RUI_RO.md trước khi tiếp tục.
- Sau mỗi mốc cập nhật TIEN_DO.md: việc làm, điều cần hiểu, bằng chứng kiểm tra, mã AC và bước tiếp.
- Cuối mỗi mốc rà rủi ro. Nếu còn rủi ro ảnh hưởng bước tiếp/nghiệm thu, báo rõ trong câu trả lời; không chỉ ghi trong file.
- Trước benchmark chính thức, mở test, dùng API có phí hoặc tuyên bố hoàn tất, rà toàn bộ rủi ro và tiêu chí phụ thuộc.
- Không tự đổi draft thành human-approved. Nhắc lại khi chưa duyệt độc lập và chưa đủ điều kiện kết luận.
- Phân biệt kiểm tra phần mềm, dev preview, evaluation đã duyệt và nghiệm thu nghiên cứu.
- Mỗi kết quả cần version mã/config/dữ liệu và artifact; không sửa ngược run/snapshot lịch sử.
- Dùng docs/TIEU_CHI_NGHIEM_THU.md; tests đạt không tự đóng mọi rủi ro.
- Workflow model: phiên làm việc chính chạy cấu hình Dev `gpt-6-luna`/`high`; chỉ gọi agent `rag_reviewer` (`gpt-6.1-sol`/`medium`) sau mỗi mốc có thể review. Reviewer chỉ đọc theo chỉ dẫn; quyền công cụ kế thừa từ phiên cha, không phải sandbox độc lập.
- Khi review bắt đầu, ghi HEAD và SHA-256 các file handoff vào scope manifest rồi đóng băng thay đổi repo cho tới khi Reviewer kết thúc. Cấu hình tối đa một child agent không khóa primary thread; tuần tự là quy tắc vận hành.
- Reviewer chỉ đọc, không sửa file, không duyệt nhãn thay người, và phải nêu finding có đường dẫn/bằng chứng cùng mã AC/rủi ro liên quan. Dev xử lý finding rồi cập nhật TIEN_DO; finding chưa xử lý phải báo trong câu trả lời và để mở trong sổ rủi ro.
