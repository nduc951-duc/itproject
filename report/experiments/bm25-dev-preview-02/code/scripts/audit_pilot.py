"""Audit dataset integrity and render a readable review queue. No LLM/API calls."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from rag_study.evaluation import validate_evaluation_file

ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest_path = ROOT / "data/manifests/pilot-v1.json"
    questions_path = ROOT / "data/evaluation/pilot-v1.questions.jsonl"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows = [json.loads(line) for line in questions_path.read_text(encoding="utf-8").splitlines()
            if line.strip()]
    errors = []
    by_hash = {}
    for source in manifest["sources"]:
        by_hash[source["source_sha256"]] = source
        for path_key, checksum_key in (("path", "source_sha256"),
                                       ("snapshot_path", "snapshot_sha256")):
            path = ROOT / source[path_key]
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest != source[checksum_key]:
                errors.append(f"Checksum mismatch: {source[path_key]}")
        raw_snapshot = json.loads((ROOT / source["snapshot_path"]).read_text(encoding="utf-8"))
        if raw_snapshot["revision_id"] != source["revision_id"]:
            errors.append(f"Revision mismatch: {source['source_id']}")
    errors.extend(validate_evaluation_file(questions_path, ROOT / "data/corpus/pilot-v1"))
    strict_errors = validate_evaluation_file(
        questions_path, ROOT / "data/corpus/pilot-v1", require_reviewed=True
    )
    if len({r["question"].strip().casefold() for r in rows}) != len(rows):
        errors.append("Duplicate normalized question text")

    stats = dict(
        corpus_id=manifest["corpus_id"],
        audited_at=datetime.now(timezone.utc).isoformat(),
        manifest_sha256=hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        questions_sha256=hashlib.sha256(questions_path.read_bytes()).hexdigest(),
        document_count=len(manifest["sources"]), question_count=len(rows),
        source_utf8_bytes=sum(s["utf8_bytes"] for s in manifest["sources"]),
        paragraph_count=sum(s["paragraph_count"] for s in manifest["sources"]),
        splits=dict(Counter(r["split"] for r in rows)),
        question_types=dict(Counter(r["question_type"] for r in rows)),
        reviews=dict(Counter(r["review"]["status"] for r in rows)),
        answerable=sum(r["answerable"] for r in rows),
        unanswerable=sum(not r["answerable"] for r in rows),
        source_anchor_count=sum(len(group) for r in rows for group in r["evidence_sets"]),
        structural_errors=errors, review_gate_errors=strict_errors,
        benchmark_ready=not errors and not strict_errors,
        warning="Data integrity audit only. No retrieval or answer quality was measured. "
                "Draft labels are agent-authored and require independent human review.",
    )
    report = ROOT / "report/pilot-v1-data-audit.json"
    report.write_bytes((json.dumps(stats, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

    review = [
        "# Pilot v1 — hàng chờ duyệt 40 câu hỏi",
        "",
        "**Đây là bản xem sinh tự động. Sửa nhãn ở pilot-v1.questions.jsonl, không sửa file này.**",
        "Tất cả câu hiện là nháp do agent soạn và đối chiếu nguồn; chưa được người duyệt độc lập.",
        "Không dùng điểm test để chọn cấu hình. Việc xây/duyệt câu hỏi diễn ra trước khi khóa test.",
        "",
        "Khi duyệt, đọc nguồn; kiểm tra đáp án đúng và đủ, không có đáp án thay thế bị bỏ sót. "
        "Câu ngoài phạm vi cần kiểm tra toàn corpus. Sau đó sửa review.status=approved, "
        "reviewer và reviewed_at (YYYY-MM-DD) trong JSONL. Không duyệt hàng loạt chỉ vì validator đạt.",
        "",
    ]
    for row in rows:
        review.extend([
            f"## {row['question_id']} — {row['question_type']} / {row['split']}",
            "",
            f"**Câu hỏi:** {row['question']}", "",
            f"**Đáp án nháp:** {row['reference_answer'] or '(Không có đáp án trong corpus)'}", "",
            f"**Nhóm:** {row['group_id']} — **Duyệt:** {row['review']['status']}", "",
        ])
        for index, group in enumerate(row["evidence_sets"], 1):
            review.append(f"Tập bằng chứng {index} (cần đủ tất cả các phần):")
            review.append("")
            for anchor in group:
                source = by_hash[anchor["source_sha256"]]
                path = Path(source["path"]).name
                review.extend([
                    f"- [{source['title']}](../corpus/pilot-v1/{path}), "
                    f"ký tự [{anchor['char_start']}, {anchor['char_end']}), "
                    f"[phiên bản gốc]({source['source_url']})",
                    "",
                    "> " + anchor["quote"].replace("\n", "\n> "),
                    "",
                ])
        if not row["answerable"]:
            review.extend(["Chưa có người xác nhận độc lập rằng toàn corpus không chứa đáp án.", ""])
    review_path = ROOT / "data/evaluation/pilot-v1-review.md"
    review_path.write_bytes(("\n".join(review) + "\n").encode("utf-8"))

    attribution = [
        "# Pilot v1 — nguồn và giấy phép",
        "",
        "Văn bản trích từ các tác giả đóng góp Wikipedia tiếng Việt, theo CC BY-SA 4.0.",
        "Giấy phép: https://creativecommons.org/licenses/by-sa/4.0/",
        "Điều kiện tái sử dụng: https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use#7._Licensing_of_Content",
        "",
        "Các file TXT là bản dẫn xuất: chỉ đoạn mở đầu, chỉ paragraph đủ dài, gộp khoảng trắng, "
        "bỏ số tham chiếu, lỗi hiển thị, bảng và media; không chỉnh sửa ý nghĩa. "
        "Raw JSON giữ HTML từ API theo revision. Không sử dụng giấy phép văn bản cho hình ảnh.",
        "",
        "Câu hỏi/đáp án nháp và file xem có trích nội dung cũng được phát hành theo CC BY-SA 4.0.",
        "",
    ]
    for source in manifest["sources"]:
        attribution.extend([
            f"## {source['title']}",
            f"- File: {source['path']}",
            f"- Bản gốc: {source['source_url']}",
            f"- Tác giả/lịch sử: {source['history_url']}",
            f"- Revision: {source['revision_id']}; ngày sửa nguồn: {source['revision_timestamp']}",
            f"- Lấy lúc UTC: {source['retrieved_at']}",
            f"- SHA-256 TXT: {source['source_sha256']}",
            "",
        ])
    (ROOT / "data/pilot/ATTRIBUTION.md").write_bytes(("\n".join(attribution) + "\n").encode("utf-8"))
    print(json.dumps({key: value for key, value in stats.items()
                      if key not in ("review_gate_errors",)}, ensure_ascii=False, indent=2))
    print(f"Review gate: {len(strict_errors)} errors; benchmark_ready={stats['benchmark_ready']}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())