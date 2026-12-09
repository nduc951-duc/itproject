# M20 — reviewer findings và xử lý

## Snapshot được review
Verdict: NEEDS FIX. HEAD b2dfde7405add01fdf92478facd2522a72bed6f0. Manifest moc-20-review-scope.json xác nhận 5/5 SHA-256 khớp trước/sau. Reviewer read-only; không test/benchmark, tải model, hoặc inspect/approve labels.

## Findings
| Severity | Finding | AC/RV | Xử lý dev |
|---|---|---|---|
| Important | ANN Recall denominator k sai khi filter chỉ còn ít hơn k điểm; empty set/tie handling chưa đủ. | AC-V01/V02, AC-M01; RV-07 | Dùng k_eff=min(k, eligible count), denominator exact reference size; empty reference score null/tách riêng; tie-aware credit, unique IDs và returned count. |
| Minor | Pre-filter bị diễn tả như tất yếu dùng exact scoring. | AC-L01/L02, AC-V02; RV-07 | Tách filter eligible subset khỏi lựa chọn exact hay ANN trên subset. |
| Minor | Full IVF-Flat probing bị gọi “near exact”. | AC-L02, AC-V01; RV-07 | Ghi full-list scan exact theo cùng metric/precision; quantized IVF vẫn approximate. |

## Trạng thái sau xử lý
Dev sửa Bài 13/report 12, TIEN_DO và sổ rủi ro. Đây là xử lý của tác giả, chưa phải confirmation độc lập. Chưa chạy benchmark, không đổi AC, chưa chọn backend; nghiệm thu giữ 3/63 = 4.8%.

## Confirmation
Reviewer PASS cho cả 3 fixes M20: eligible-set denominator/ties/empty-query, filter-vs-search distinction, IVF-Flat exactness condition. 5/5 hashes khớp; không thay đổi HEAD. Một Minor status trong TIEN_DO/RUI_RO nói M19 confirmation pending, dù M19 PASS. Dev đã sửa đồng bộ; cần xác nhận hash status changes. Không backend/benchmark/AC nào được nghiệm thu.
## Status follow-up
Reviewer phát hiện TIEN_DO vẫn có hai câu stale nói chưa confirmation. Đã sửa cả heading trạng thái M20 và bullet lịch sử để ghi verdict gốc NEEDS FIX, sau đó fix-confirmation PASS. Chờ status-only confirmation cuối; benchmark/backend/AC vẫn mở.Final status-only confirmation PASS: both stale M20 status statements updated, 3/3 hashes match, M19 pass reflected; no backend/benchmark/AC claim.