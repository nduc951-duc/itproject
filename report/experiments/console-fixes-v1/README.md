# Vòng sửa và kiểm thử console với Ollama

Ngày 28/11/2026. Bản chạy hiện hành dùng mã trong thư mục gốc. Worktree và snapshot trước đây vẫn dùng để đối chiếu số liệu lịch sử. [Phiên bản môi trường, digest hai model và checksum mã](final-environment.json).

| Vòng | Đầu vào và cách kiểm | Kết quả |
|---|---|---|
| Tái hiện bằng test | Cùng tag khác digest khi mở lại DB; đổi digest trước truy vấn; hai lần tìm BM25 | Cả ba test mới đều fail trên mã trước sửa: index được tái dùng, truy vấn vẫn chạy, và mỗi truy vấn quét cosine thêm một lần. |
| Sửa index | Pin digest từ /api/tags, kiểm tra trước/sau embedding tài liệu và câu hỏi; dùng cache theo digest. Thêm test model đổi ngay trong lúc embed. | Index cũ không được nhận như cùng cấu hình; đổi model giữa build không tạo DB; đổi giữa truy vấn không gọi vector search. Index cũ thiếu digest cần dựng mới trước dense/hybrid. |
| Test thật 1 | Hỏi keo, xem S1/S2, nhập S99, hỏi cước ngoài tài liệu; thử file riêng, file thiếu và định dạng sai. | Hai nguồn chung heading được tách ra ở ký tự [572,614) và [616,850); mỗi nguồn có text, hạng và chunk ID. File riêng mở được. Đường dẫn thiếu có thông báo tiếng Việt. Lượt đầu vẫn nhắc thừa băng keo trong đáp án silicone. [Phiên thật](live.json) |
| Test thật 2 | Chỉnh prompt theo đối tượng, hỏi lại tuýp keo đã mở, cuộn băng keo còn nguyên và bảo hành ổ điện. | Ba phản hồi lần lượt từ chối đổi do mất niêm phong, chấp nhận đổi có điều kiện, và báo thiếu dữ liệu thời hạn bảo hành. Hai đáp án đầu nêu đúng đối tượng. [Transcript](live-round2.json) |
| Khởi động độc lập | Chép mã và tài liệu sang thư mục tạm không có worktree; tạo venv mới, cài tokenizer 0.23.3 offline, dùng tokenizer đã pin và Ollama trên cùng máy. | Dựng mới SQLite và mở/thoát launcher thành công. Chưa kiểm tra máy khác hoặc Python tối thiểu 3.11. |
| Replay | Chạy `python scripts/replay_store_retrieval.py` với archive lịch sử, digest model, hash runner, nguồn, nhãn và SQLite đã khóa. | Khớp 15 danh sách ID xếp hạng cùng độ bao phủ ở k=1…5. Runner không ghi đè kết quả lịch sử. |
| Hồi quy cuối | `python -W error::ResourceWarning -m unittest discover -s tests -v` tại repo gốc | **237/237 đạt**. [Log từng test](suite-final.txt) |

## Chi phí riêng của BM25

Trước sửa, mỗi truy vấn BM25 dùng exact cosine để lấy lại toàn kho rồi dựng lại chỉ mục từ vựng. Bản mới đọc trực tiếp text/metadata và cache BM25 trong phiên theo fingerprint. Script dùng mã retriever cũ từ ZIP đã đóng băng, tạo dữ liệu xác định, làm nóng một lượt, sau đó đo 25 truy vấn ở mỗi quy mô. P95 dùng nearest rank. Top 5 của từng truy vấn khớp trước/sau. Đây là đo cục bộ trên fixture 64 chiều, không bao gồm sinh câu trả lời hoặc thời gian tải model. [Script](profile_bm25.py) · [Mẫu đo thô](profile-verified.json)

| Số chunk | P50 trước → sau | P95 trước → sau |
|---:|---:|---:|
| 80 | 1,823 → 0,081 ms | 2,046 → 0,101 ms |
| 800 | 15,981 → 0,345 ms | 16,785 → 0,435 ms |

Tái đo từ thư mục gốc: `python report/experiments/console-fixes-v1/profile_bm25.py lan-do-moi.json`. Thời gian phụ thuộc máy. Reviewer kiểm tra mã và log ở vòng đầu, yêu cầu lưu runner, phiên bản và kiểm tra model đổi giữa lệnh; bản cuối đã bổ sung các bằng chứng này. RV-01/RV-07/RV-08 còn mở cho nhãn, chất lượng áp dụng điều kiện ngoài các câu đã thử và PDF/OCR. Vòng kiểm thử không mở tập test nghiên cứu.
