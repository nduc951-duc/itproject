# So sánh chunking trên tài liệu chính sách cửa hàng

Ngày 28/11/2026. Phép kiểm tra phát triển dùng một file Markdown tự xây dựng bằng tiếng Việt, gồm danh mục hàng và ba mục chính sách. Manifest v2 khóa checksum file. Bộ câu hỏi nằm riêng trong data/evaluation/store-policy-v2-dev-v1.jsonl. Năm câu thuộc bốn nhóm: hư hỏng khi giao, trạng thái đóng gói, đổi hàng khi chọn nhầm và câu hỏi ngoài phạm vi. Hai câu cùng nhóm đổi hàng cùng thuộc dev. Cả năm hàng dữ liệu đều là draft. Người dùng đã xác nhận nội dung đáp án bóng đèn ở phiên trước; việc duyệt riêng các neo ký tự và các tập bằng chứng thay thế còn mở. Câu ngoài phạm vi hỏi thời hạn bảo hành; toàn văn chính sách chỉ quy định điều kiện đổi, giao bù và phí.

## Phép đo

Chạy BM25 trên cùng văn bản, giữ k1 = 1,2 và b = 0,75. Dùng 4 thuật toán E5 × 2 ngân sách (256/512 token) × 2 mức overlap (0/38 hoặc 0/77 token tương ứng). Với từng câu, bộ chấm so dải ký tự nguồn trong top k với dải ký tự bằng chứng nháp. Ví dụ, một câu có một neo: bao phủ hoàn toàn neo cho điểm 1/1, thiếu một phần neo cho điểm 0/1. Câu ngoài phạm vi có điểm null. Không chạy generator trong phép đo này.

| Chiến lược | Chunk | Đủ neo top 1 | Đủ neo top 5 |
|---|---:|---:|---:|
| fixed_window | 1 | 4/4 | 4/4 |
| paragraph_aware_window | 1 | 4/4 | 4/4 |
| structure_first_child | 8 | 4/4 | 4/4 |
| sentence_packed_heuristic | 8 | 4/4 | 4/4 |

Bốn tổ hợp ngân sách và overlap trong mỗi hàng cho cùng kết quả trên ví dụ này. Với chỉ một chunk, tìm trúng cũng đồng nghĩa đưa cả tài liệu vào context. Mẫu quá nhỏ để phân biệt hiệu quả xếp hạng hay đánh giá embedding tiếng Việt.

## Tái lập

Từ thư mục gốc, chạy bằng môi trường Python của dự án có tokenizers và asset E5 đã pin ở worktree. Đối số cuối là file mới.

    python report/experiments/store-policy-dev-v1/replay.py replay-local.json

results.json chứa Document/Block đã chuyển đổi, dải nguồn của passage, thứ hạng theo câu, điểm và checksum. Hai lần chạy cho JSON trùng SHA-256. Các phiên bản file giao cho reviewer nằm trong scope.txt. Chưa mở test hoặc chạy benchmark chính thức.
