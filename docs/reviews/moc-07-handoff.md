# Handoff review — mốc 07 (thử quy trình)

- Phạm vi: kiểm tra trạng thái repo sau khi cài workflow Dev/Reviewer.
- Commit nền HEAD: `41befe172e618d9aa1be68d8d530905a05e07c96`; thay đổi mốc 07 nằm trong working tree.
- Snapshot dành cho lần review xác nhận: [moc-07-review-scope.json](moc-07-review-scope.json), gồm SHA-256 đầu vào tracked và untracked. Trong lúc Reviewer chạy, không sửa repo.
- File chính: `.codex/config.toml`, `.codex/agents/rag_dev.toml`, `.codex/agents/rag_reviewer.toml`, `docs/quy-trinh-dev-reviewer.md`, `AGENTS.md`, `TIEN_DO.md`.
- AC đề nghị xem: AC-G02, AC-R01, AC-R02, AC-R03, AC-L01, AC-L04; chỉ báo trạng thái, không tự tick đạt.
- Rủi ro cần đối chiếu: RV-01, RV-02, RV-03, RV-05, RV-07 và các rủi ro vận hành trong `docs/RUI_RO.md`.
- Câu hỏi: tiến độ hiện tại có tuyên bố vượt quá bằng chứng không? Mốc tiếp theo có đúng thứ tự phụ thuộc và đủ điều kiện nghiên cứu chưa?
- Hạn chế: chỉ dẫn Reviewer không sửa file là quy tắc hành vi, không phải sandbox kỹ thuật; nhãn pilot vẫn draft, review này không phải phê duyệt nhãn hay nghiệm thu nghiên cứu.
