# M22 — reviewer findings và xử lý

## Snapshot review
Reviewer verdict: NEEDS FIX. HEAD `b2dfde7405add01fdf92478facd2522a72bed6f0`; 5/5 hashes khớp; read-only, không thí nghiệm/model/API/label inspection.

## Findings
| Severity | Finding | Mapping | Xử lý dev |
|---|---|---|---|
| Important | Citation precision trộn claim numerator với pair denominator; claim coverage không thể hiện AND/OR evidence sufficiency. | AC-M01/M04, AC-E03/E04; RV-07 | Tách unique claim-citation pair precision khỏi claim-level coverage; dedupe duplicate links; evidence sets OR across alternatives/AND within jointly required sources; thêm ví dụ tính tay: 2 citations valid, valid+invalid, jointly necessary sources. |
| Minor | Chưa có zero-denominator, exclusion và micro/macro aggregation policy; refusal có thể hưởng điểm rỗng sai hoặc bị âm thầm loại. | AC-M01/M06, AC-E03/E04; RV-07 | Zero denominator thành null, log eligible/excluded counts; answerable refusal chấm completeness/correctness 0/false refusal; refusal unanswerable sang confusion matrix; answer/ refusal coverage bên cạnh conditional metric; report micro và macro theo query. |
| Minor | Risk ledger snapshot nói M21 confirmation còn chờ. | AC-L01; RV-07 | Đã cập nhật M21 final confirmation PASS và M22 finding status sau xử lý. |

Fixes đã cập nhật lesson, report, TIEN_DO và docs/RUI_RO.md; cần confirmation độc lập. Không AC được đóng; acceptance vẫn 3/63 = 4.8%. Không chạy tests/benchmark/model/API; không duyệt nhãn. RV-01/RV-02/RV-07/RV-08/RV-09/RV-10 còn mở.
## Confirmation follow-up
Reviewer xác nhận denominator/null/refusal/micro-macro và RV-07 status đã sửa; phát hiện một mâu thuẫn Important còn lại: cặp citation được định nghĩa chỉ hỗ trợ claim khi thuộc evidence set đầy đủ, nhưng ví dụ claim A AND B chỉ cite A vẫn có precision 1/1. Dev đã sửa: pair support đo contribution từng link tới thành phần được annotate; chỉ claim coverage yêu cầu đủ toàn bộ AND-set/OR alternative. Ví dụ 1/1 precision và 0/1 coverage giữ nguyên. Chờ final confirmation read-only; AC vẫn 3/63.
## Trạng thái final
Final confirmation PASS: pair support đo theo contribution annotate; AND/OR complete evidence sets chỉ áp dụng claim coverage; ví dụ được xác nhận nhất quán lesson/report. 2/2 hashes khớp, HEAD không đổi. Finding M22 đã đóng về wording/protocol; không đóng AC hoặc benchmark gate. Không có test/benchmark/model/API/label inspection.