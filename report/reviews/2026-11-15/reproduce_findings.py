"""Non-destructive review probes. Synthetic fixtures never alter pilot labels."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from rag_study.retrieval import Passage, SearchHit
from rag_study.retrieval_experiments import run_bm25
from rag_study.retrieval_metrics import evidence_metrics
from rag_study.source_evidence import validate_source_question

ROOT = Path(__file__).resolve().parents[3]


def main():
    source = "Dữ liệu thử nghiệm."
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    row = dict(
        schema_version=2, question_id="synthetic-review-only",
        question="Mật độ nào chưa được tài liệu mô tả?",
        question_type="unanswerable", group_id="fixture", split="dev",
        answerable=False, reference_answer=None, evidence_sets=[],
        review=dict(status="approved", reviewer="synthetic-fixture-not-a-real-review",
                    reviewed_at="2026-11-15"),
    )
    evidence = {}
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        corpus = folder / "corpus"
        corpus.mkdir()
        (corpus / "source.txt").write_bytes(source.encode("utf-8"))
        questions = folder / "questions.jsonl"
        questions.write_text(json.dumps(row, ensure_ascii=False), encoding="utf-8")
        result = run_bm25(questions, corpus, folder / "run")
        evidence["readiness_with_zero_answerable_questions"] = dict(
            benchmark_ready=result["benchmark_ready"],
            answerable_count=result["answerable_count"],
            evidence_recall=result["metrics"]["evidence_recall"],
            interpretation="Current readiness flag represents metadata gate only; "
                           "not sufficient to certify a benchmark.",
        )
        row["review"]["reviewed_at"] = "20261115"
        errors = validate_source_question(row, {digest: source}, require_reviewed=True)
        evidence["non_documented_review_date_format"] = dict(
            value="20261115", validation_errors=errors,
            accepted=not errors,
            expected_contract="YYYY-MM-DD",
        )

    # Demonstrate a limitation, not a bug against the declared exact-range metric.
    anchor = dict(source_sha256=digest, char_start=0, char_end=8, quote="abc\n\ndef")
    hits = [
        SearchHit(Passage("left", digest, "synthetic.txt", 0, 3, "abc"), 1.0),
        SearchHit(Passage("right", digest, "synthetic.txt", 5, 8, "def"), .5),
    ]
    evidence["strict_anchor_spanning_blank_line"] = dict(
        metrics=evidence_metrics([[anchor]], hits, 2),
        interpretation="Both text parts are present, but missing source whitespace "
                       "prevents full exact-range coverage. Annotation policy must address this.",
    )
    preview = ROOT / "runs/2026-11-15-bm25-dev-preview-01"
    if preview.exists():
        manifest = json.loads((preview / "manifest.json").read_text(encoding="utf-8"))
        evidence["run_code_identity"] = dict(
            git_commit=manifest.get("git_commit"),
            code_sha256=manifest.get("code_sha256"),
            installed_versions=manifest.get("installed_versions"),
            recorded_python=bool(manifest.get("python")),
        )
    for name in ("data/manifests/pilot-v1.json", "data/evaluation/pilot-v1.questions.jsonl"):
        evidence.setdefault("input_sha256", {})[name] = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
    manifest = json.loads((ROOT / "data/manifests/pilot-v1.json").read_text(encoding="utf-8"))
    errors = []
    for item in manifest["sources"]:
        for file_key, hash_key in (("path", "source_sha256"), ("snapshot_path", "snapshot_sha256")):
            if hashlib.sha256((ROOT / item[file_key]).read_bytes()).hexdigest() != item[hash_key]:
                errors.append(item[file_key])
    rows = [json.loads(line) for line in (ROOT / "data/evaluation/pilot-v1.questions.jsonl")
            .read_text(encoding="utf-8").splitlines()]
    evidence["pilot_integrity"] = dict(
        source_count=len(manifest["sources"]), question_count=len(rows),
        approved_count=sum(r["review"]["status"] == "approved" for r in rows),
        checksum_errors=errors,
    )
    git = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "HEAD"],
                         capture_output=True, text=True)
    evidence["git_has_checkpoint"] = git.returncode == 0
    return evidence


if __name__ == "__main__":
    evidence = main()
    output = Path(__file__).with_name("review-evidence.json")
    output.write_bytes((json.dumps(evidence, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(json.dumps(evidence, ensure_ascii=False, indent=2))