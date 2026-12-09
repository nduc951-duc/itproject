# M19 reviewer handoff

## Scope
Read-only scholarly and progress review of the Vietnamese embedding study and its report. Review source-to-claim accuracy, correct interpretation of published metrics, distinctions between benchmark evidence and project results, protocol fairness, risk/acceptance status, and whether TIEN_DO.md accurately reports completion.

## Files
- docs/hoc-cung-du-an/12-embedding-tieng-viet.md
- report/11-embedding-tieng-viet.md
- TIEN_DO.md
- docs/RUI_RO.md
- reference/reading-matrix.csv

Frozen snapshot SHA-256 values and HEAD are in moc-19-review-scope.json. Do not edit files, run tests/benchmarks, download models, open evaluation data, or approve labels. Report findings with severity, file/section evidence, and AC/RV mapping. Check before/after hashes; any mismatch invalidates review.

## Review focus
1. Are VN-MTEB retrieval versus six-task average and translated-data caveat represented accurately?
2. Does the ViRE rank aggregation avoid being treated as absolute score or local evidence?
3. Are model card results, version distinctions, input instructions, dimensions/context and license claims properly bounded?
4. Is the proposed local protocol sufficient to prevent leakage and uncontrolled variables?
5. Do criteria and risk tracking remain honest; no benchmark/model-selection/acceptance claim is overstated?
6. Any material technical or scholarly issue that would mislead the student?
