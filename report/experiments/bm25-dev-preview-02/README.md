# Dev preview 02 — full artifact

Code checkpoint e4bb513, working tree sạch lúc chạy. Chỉ 24 dev, không chấm test. Nhãn vẫn draft.

- manifest.json: dữ liệu/config, code hash, Git identity và môi trường.
- code/: mã đã dùng, normalized LF.
- questions.jsonl: chỉ câu được chấm.
- predictions.jsonl: đầy đủ thứ hạng, nguồn/range và metric từng câu.
- summary.json: số đo và acceptance gates.
- artifact-sha256.json: hash các file run lúc lưu trữ, không gồm chính file hash và README.

Replay đã dùng Python isolated mode, nạp code snapshot và corpus/nhãn đúng hash. Dữ liệu nguồn không nằm trong run; dùng data/corpus/pilot-v1 và data/evaluation/pilot-v1.questions.jsonl trong repo.

Corpus, quote và nhãn dẫn xuất theo CC BY-SA 4.0; xem ../../../data/pilot/ATTRIBUTION.md. Quyền với mã không tự thay theo giấy phép văn bản.