# Quy trình Dev → Reviewer cho từng mốc RAG

## Mục tiêu

Giữ một vòng làm việc tuần tự để người dùng theo kịp: một model làm Dev, sau đó một model khác đọc độc lập và phản biện tiến độ theo nhận xét của giảng viên, tiêu chí nghiệm thu và sổ rủi ro. Reviewer là cổng chất lượng, không thay giảng viên hay người gán nhãn.

## Cấu hình model

- Phiên Codex mở tại repo dùng model mặc định `gpt-6-luna`, reasoning `high` (vai trò Dev).
- Agent `rag_reviewer` dùng `gpt-6.1-sol`, reasoning `medium`.
- Cấu hình ở `.codex/config.toml` và `.codex/agents/rag_reviewer.toml`. Nếu Codex chưa nhận file mới, reload/mở lại repo và kiểm tra trạng thái trust của project config.
- Cấu hình giới hạn tối đa một child agent đồng thời, nhưng không khóa primary thread. Tuần tự được đảm bảo bằng quy trình: sau khi chốt handoff, Dev không sửa repo cho tới khi Reviewer trả kết quả. Reviewer tiêu tốn lượt model riêng; chỉ gọi khi đã có một mốc cụ thể để review.

> Model/reasoning là cấu hình yêu cầu; model thực tế còn phụ thuộc quyền truy cập và phiên bản Codex của tài khoản. Nếu model không khả dụng, báo rõ và không âm thầm đổi sang model khác.

## Vòng đời mỗi mốc

1. **Dev nhận phạm vi nhỏ:** đọc `AGENTS.md`, `TIEN_DO.md`, `docs/RUI_RO.md`, AC liên quan; ghi trước mục tiêu và bằng chứng cần có.
2. **Dev thực hiện tuần tự:** giải thích kiến thức cần hiểu, thay đổi một phần, rồi chạy đúng kiểm tra cần thiết. Không sửa UI.
3. **Dev chuẩn bị handoff:** ghi các file/commit/artifact, lệnh và kết quả thật, AC đề nghị đạt, giới hạn và rủi ro chưa giải quyết. Cập nhật `TIEN_DO.md` ở trạng thái `Chờ Reviewer`, chưa đánh dấu mốc đã review. Ghi HEAD và SHA-256 của từng file đầu vào vào scope manifest; gồm cả file mới chưa được Git track. Không sửa repo cho tới khi review kết thúc.
4. **Reviewer độc lập đọc:** yêu cầu Codex gọi `rag_reviewer` sau khi Dev xong. Reviewer đọc đúng các file và checksum trong scope manifest, tự đọc diff/nguồn liên quan; không được chỉ dựa vào bản tóm tắt Dev. Reviewer không sửa file, không chạy benchmark tốn phí và không duyệt nhãn. Chỉ dẫn không sửa là quy tắc hành vi; quyền công cụ kế thừa từ phiên cha nên không xem đây là sandbox kỹ thuật.
5. **Dev xử lý:** với mỗi finding, xác minh trên code/dữ liệu; sửa finding đúng, giữ finding chưa sửa ở trạng thái mở kèm lý do/rủi ro. Sau sửa có ảnh hưởng, gọi reviewer kiểm lại phần đó.
6. **Chốt mốc:** ghi kết quả review và các finding còn mở vào `TIEN_DO.md`/`docs/RUI_RO.md`; gửi người dùng tóm tắt điều đã học, bằng chứng, việc tiếp theo và rủi ro còn lại.

## Cách gọi trong Codex

Bắt đầu phiên làm việc:

> Đọc AGENTS.md và TIEN_DO.md. Làm mốc tiếp theo với vai trò Dev, từng bước giải thích khái niệm, chỉ sửa phạm vi mốc hiện tại, không sửa UI. Trước khi kết thúc, cập nhật TIEN_DO.md và chuẩn bị handoff cho Reviewer; chưa tự kết luận mốc đã được review.

Sau khi Dev báo hoàn tất:

> Gọi agent `rag_reviewer` để review độc lập mốc vừa làm. Đọc diff, AC liên quan, TIEN_DO.md và docs/RUI_RO.md. Chỉ đọc, không sửa. Trả findings có mức độ, bằng chứng file/dòng, AC và risk ID; kết luận PASS / PASS WITH OPEN ITEMS / NEEDS CHANGES.

Rồi xử lý review:

> Dựa trên review của `rag_reviewer`, kiểm tra từng finding. Chỉ sửa finding có căn cứ; cập nhật bằng chứng và sổ rủi ro. Nếu có sửa ảnh hưởng finding, gọi Reviewer kiểm lại một lượt. Báo rõ mục nào còn mở.

## Cổng và cách phân loại

- **PASS:** không còn finding cản mốc; bằng chứng đạt đủ điều kiện của AC được đề nghị.
- **PASS WITH OPEN ITEMS:** phần nền đạt nhưng còn finding/rủi ro không cản việc học tiếp; giữ nguyên trạng thái mở, không tick AC phụ thuộc.
- **NEEDS CHANGES:** có finding làm kết quả sai, gây hiểu nhầm, thiếu bằng chứng trọng yếu, hoặc vi phạm điều kiện tiên quyết; không chuyển sang thí nghiệm phụ thuộc cho tới khi xử lý.
- Reviewer nêu finding theo thứ tự `BLOCKER`, `HIGH`, `MEDIUM`, `LOW`, luôn dẫn chứng. Đừng coi nhãn severity tự động là quyết định cuối; Dev phải xác minh và ghi lại quyết định.
- Tối đa hai lượt reviewer cho một mốc (review đầu + một lượt xác nhận sau sửa). Nếu vẫn còn bất đồng/finding, báo người dùng; không lặp vô hạn.
- Tests pass chứng minh hành vi phần mềm đã kiểm tra, không tự chứng minh độ đúng nhãn, tính đại diện corpus hay kết luận nghiên cứu.

## Mẫu handoff tối thiểu

- Mốc / phạm vi:
- Commit HEAD và scope manifest SHA-256:
- File đầu vào cùng SHA-256, gồm file untracked:
- File và artifact liên quan:
- Lệnh kiểm tra + đầu ra:
- AC đề nghị đạt / còn mở:
- Rủi ro liên quan:
- Câu hỏi cụ thể cần Reviewer tập trung:

Lưu review có giá trị dài hạn theo `docs/reviews/moc-XX-review.md`; mỗi mốc là snapshot mới, không ghi đè review cũ. Với review thử hiện tại, lưu ngày và nói rõ đây là đánh giá tiến độ kỹ thuật, chưa phải nghiệm thu luận văn.
