# M19 — reviewer findings và xử lý

## Snapshot được review
Verdict: NEEDS FIX. HEAD b2dfde7405add01fdf92478facd2522a72bed6f0. Manifest moc-19-review-scope.json xác nhận 5/5 SHA-256 khớp trước/sau. Reviewer read-only; không test/benchmark, không tải model và không đọc/duyệt labels.

## Findings
| Severity | Finding | AC/RV | Xử lý dev |
|---|---|---|---|
| Important | Cùng token cap vẫn có thể đưa khác đoạn văn vào encoder do tokenizer/prefix khác; full source range overstate evidence encoded. | AC-B02/AC-M01; RV-07/RV-09 | Bài 12/report 11 khóa cùng source slice qua mọi tokenizer, cấm silent truncation, lưu hash/encoded extent. |
| Important | Source anchors không định nghĩa passage qrels/denominator; multi-evidence, OR alternatives và overlap làm Recall/MRR mơ hồ. | AC-M01/M02/M04/M05/M06, AC-B03; RV-01/RV-07/RV-09 | Đã yêu cầu frozen reviewed qrels, evidence units, AND/OR, overlap dedup, MRR scope, unanswerable exclusion, evidence coverage riêng. |
| Minor | ViRE Table 8 cần đủ configuration. | AC-L01/L03; RV-07 | Đã nêu v2+TF-IDF hạng nhất Legal; v2+BM25 hạng nhì Legal và cross-domain. |
| Minor | Legal Zalo wording không tự chứng minh contamination. | AC-L01/AC-D10; RV-07/RV-09 | Đã ghi training split; non-use in training là tác giả tuyên bố, chưa xác minh độc lập. |

## Trạng thái sau xử lý
Dev đã sửa Bài 12/report 11, TIEN_DO và sổ rủi ro. Đây là xử lý tác giả, chưa phải confirmation độc lập. Chưa benchmark, không đổi AC, không đóng RV-01/RV-07/RV-09. Tiến độ giữ 3/63 = 4.8%.

## Confirmation
Reviewer xác nhận PASS: cả bốn finding gốc đã được sửa nhất quán ở lesson/report; 5/5 hashes khớp và HEAD không đổi. Đây chỉ đóng wording/protocol findings; không chọn embedding model, không xác nhận local benchmark, không đóng RV-01/RV-09 hoặc AC. Không chạy experiment/model/download/labels.