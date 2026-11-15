# Evaluation set

questions.example.jsonl is a tiny, synthetic example to demonstrate the annotation format. It is not a thesis benchmark. Answerable questions point to an exact quote in a source DocumentBlock; unanswerable questions have a null reference answer and no evidence.

Build the real set from permitted Vietnamese documents. Review every question and quote manually, include direct lookup, paraphrase, multi-source, table/image/OCR, and unanswerable cases, then freeze a held-out test split before tuning retrieval.