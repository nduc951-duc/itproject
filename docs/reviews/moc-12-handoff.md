# Handoff review — mốc 12: mở rộng corpus RAG tiếng Việt

- Phạm vi: review rights/provenance, source revision, source blob/checksum, loại tài liệu và tính chính xác/giới hạn các bản tóm lược; rà consistency của manifest, report, progress, AC-D10/D11, RV-09/RV-10 và reading matrix.
- Corpus v2 additive: kế thừa 2 file Nôm-VN v1 không sửa; thêm 2 Markdown nguồn Microsoft tại các commit đã pin và 2 summary AI-assisted dạng draft dựa metadata/abstract của bài CTU/Acadlore. Tổng 6 tài liệu ingest, 4 tổ chức nguồn; đây không phải corpus đại diện hay benchmark.
- Source snapshots Microsoft: MIT; source Git blob IDs 09e022d188d80132ed1cccfa9af36fcafa870554 và ad36005ae5f7b01fb49c4de82d800de7e57d7121 đã khớp. Mỗi repository có license snapshot riêng. Các media không được copy.
- Link-only: HOU vì quyền tái phân phối chưa rõ; ViHERMES vì gated access/form và license/điều kiện; ViCH-QA vì license riêng của dataset chưa xác minh. Không gửi request hay tải dữ liệu.
- Summary CTU/JORIT là AI-assisted, chưa human review; dựa abstract/trang đầu, số liệu là author-reported, chưa đọc toàn văn/tái lập. Bài học Microsoft có yếu tố bản dịch, một nguồn tuyên bố dịch bằng AI.
- Artifact chính: data/corpus/rag-vietnamese-v2/, data/manifests/rag-vietnamese-v2.json, report/04-audit-mo-rong-corpus-rag-vietnamese-v2.md, TIEN_DO.md, docs/RUI_RO.md, docs/TIEU_CHI_NGHIEM_THU.md, reference/reading-matrix.csv.
- Kiểm tra Dev: manifest JSON parse; 6/6 corpus SHA-256 khớp; 3/3 license snapshot khớp; 24 CSV data rows, 6 columns; Microsoft Git blob IDs khớp; git diff --check sạch. Không chạy suite, OCR, ingestion, retrieval hay benchmark.
- AC-D10/D11 chưa tick. Rủi ro RV-09/RV-10/RV-08 còn mở. Không sửa UI.
- HEAD: 41befe172e618d9aa1be68d8d530905a05e07c96.
- Canonical input scope SHA-256: 6c64bff9116e358fca839acbc159d7da430545685f5aae9304843662af44f057; reviewer input files are pinned in docs/reviews/moc-12-review-scope.json. Repo đóng băng trong lượt review.
- Reviewer chỉ đọc, không sửa file. Trả findings theo severity kèm path/evidence/AC/RV; nếu không có finding thì ghi PASS WITH OPEN ITEMS nếu appropriate.
