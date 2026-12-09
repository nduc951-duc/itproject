# M21 — kết quả review và xác nhận findings

## Vòng 1
Verdict: PASS WITH OPEN ITEMS. HEAD `b2dfde7405add01fdf92478facd2522a72bed6f0`; 5/5 hashes khớp trước/sau; không sửa file hoặc chạy thí nghiệm. Hai Minor: (1) recall ceiling cần cùng relevance unit/denominator, evidence coverage có ceiling riêng; (2) không diễn đạt score normalization như điều kiện toán học bắt buộc. Mapping: AC-T03/T04, AC-M01/M02, AC-T02, AC-L02/L03; RV-07.

## Fix và confirmation
- Bài 14 và report 13 đã sửa: final Recall@k ≤ candidate Recall@R chỉ khi unit/qrels/denominator trùng; evidence coverage tính riêng trên source-range union và units phù hợp.
- Score normalization được mô tả là controlled baseline. Identity/raw-score ablation được cho phép nếu trọng số tune trên dev, log score scale, candidate depth và missing-score policy.
- Confirmation vòng 1 khớp 2/2 SHA-256 và HEAD; reviewer phát hiện một câu ở bài học nói weighted fusion “vì cần chuẩn hóa”. Đã sửa thành “cần khóa phép biến đổi score, trọng số và missing-score policy”; normalization vẫn là baseline lựa chọn. Final confirmation: PASS, 2/2 hashes khớp, HEAD không đổi. Finding wording đã đóng; không đóng AC hoặc readiness.
- Không chạy tests/benchmark, tải model hay duyệt nhãn. Không AC nào được đóng; acceptance vẫn 3/63 = 4.8%.

## Giới hạn
Review chỉ xét lý thuyết và protocol của hai tài liệu; không xác nhận retrieval gains, latency, model phù hợp tiếng Việt, gold labels hay benchmark readiness. M19/M20 fixes vẫn chưa được reviewer confirmation.