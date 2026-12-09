# Source audit — Basic Vietnamese PDF

**Version 2 — 15 November 2026**  
**State:** local source audit complete for two selected pages; OCR experiment not started.

## Decision

Use Basic Vietnamese as a small, non-commercial sample for a controlled digital-PDF versus rasterized-page pilot. Use only physical PDF pages 76 and 119 (printed pages 66 and 109) in this first sample. Keep the original source PDF outside the repo; keep only attributed page derivatives, draft text, and the manifest in `data/pilot/raw/msu-basic-vietnamese/`.

## Source and license

The book page states CC BY-NC 4.0 “except where otherwise noted.” Its Image Credits page lists third-party cover images; PDF body pages contain Media Attributions labels. The selected pages were checked programmatically and visually: no embedded raster images, only text/bullets and simple vector shapes. The cover, H5P material, and pages with unaudited media are excluded. No commercial reuse is permitted under this source choice.

The source PDF downloaded from the official endpoint on 2026-11-15 is 6,622,946 bytes, PDF 1.7, 354 physical pages, SHA-256 `749aba2c7f6d8d583de68a9966aa80ba7eaa072ee7c24253e40f2f10b83963ed`. It was not copied into the repository.

## Page-level audit

| Physical page | Printed page | Extracted characters | Word boxes | Embedded raster images | Vector drawings | Visual audit |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 76 | 66 | 853 | 126 | 0 | 3 | Text and vocabulary bullets on colored vector background; no photograph/figure |
| 119 | 109 | 889 | 169 | 0 | 1 | Vietnamese number examples and bullets; no photograph/figure |

Parser used only for this audit: temporary PyMuPDF 2.1 outside the project environment; extraction `Page.get_text('text', sort=True)`; rasterization 300 DPI. The project dependencies remain unchanged.

## Artifacts

- `data/pilot/raw/msu-basic-vietnamese/manifest.json`: file hash, tool, page IDs, source/output hashes, limitations.
- `p076-printed-066-raster-300dpi.png`, `p119-printed-109-raster-300dpi.png`: clean rasterized pages, not natural scans.
- `*-native-text-draft.txt`: machine-extracted candidate references; not human-checked, not gold.
- `README.md`, `ATTRIBUTION.md`: license scope, attribution, inclusion/exclusion rules.

## Limitations / next checks

- Only two pages; not the planned 20–30-page gold set and not representative of all layouts or scan quality.
- Native text has not been checked line-by-line by a human; no CER/WER can be reported yet.
- Rasterization does not simulate scan noise, skew, shadow, page curvature, faded ink or historical OCR.
- No OCR was run. No parser comparison, conversion metric or downstream retrieval measurement exists.
- Selected pages have no embedded raster images, but the book contains other third-party media; the license audit is limited to these selected pages.
- User should review the draft transcription before it becomes gold text.

## Conclusion

The file-level checks confirm this is a text-bearing PDF suitable for a controlled two-page pilot, and both selected pages can be rasterized without including embedded raster images. The license permits non-commercial reuse of the book content except for separately noted assets, which were avoided for these pages. This audit supports creating sample artifacts only; it does not meet AC-P01..P07 or close RV-08.

## Review record — Version 2

M10 received `PASS WITH OPEN ITEMS` in two reviewer rounds. The content finding that Bài 07 still described the sample as uninspected was fixed. Reviewer verified 21/21 input hashes and unchanged HEAD in the confirmation scope. The original scope snapshot is preserved; its handoff count and stored aggregate digest had metadata errors. The canonical digest recomputed from the 21 listed `path + SHA-256` leaves is recorded in `docs/reviews/moc-10-review-confirmation.md`; that post-review normalization was not independently reviewed. AC-P01..P07 remain unchecked and the audit does not establish OCR accuracy.