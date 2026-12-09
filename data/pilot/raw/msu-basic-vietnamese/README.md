# Basic Vietnamese — sample audit and rasterization pilot

Nguồn: Tung Hoang, *Basic Vietnamese*, Michigan State University Libraries Open Books.

- Official digital PDF endpoint: https://openbooks.lib.msu.edu/vietnamese/open/download?type=pdf
- License page: https://openbooks.lib.msu.edu/vietnamese/front-matter/introduction/
- Image credits page: https://openbooks.lib.msu.edu/vietnamese/front-matter/image-credits/
- Accessed/downloaded: 2026-11-15
- License stated by the book: Creative Commons Attribution-NonCommercial 4.0 International, **except where otherwise noted**.
- Local source PDF SHA-256: `749aba2c7f6d8d583de68a9966aa80ba7eaa072ee7c24253e40f2f10b83963ed` (6,622,946 bytes; PDF 1.7; 354 physical PDF pages). The source PDF is not included in this repository; it was kept in a temporary audit folder.
- Audit parser: PyMuPDF 2.1, installed temporarily outside the repository. No dependency was added to the project.

## Selected pages

| Physical PDF page | Printed page | Image check | Saved artifact |
| ---: | ---: | --- | --- |
| 76 | 66 | 0 embedded raster images; 3 vector drawing objects; visually checked as text, bullets and background shapes | `p076-printed-066-raster-300dpi.png` |
| 119 | 109 | 0 embedded raster images; 1 vector drawing object; visually checked as text and bullets | `p119-printed-109-raster-300dpi.png` |

Each selected page was rasterized cleanly from the digital PDF at 300 DPI. This creates a controlled **scan simulation** only. It has no paper texture, skew, blur, shadows, print artifacts or scanner noise, so it must not be labeled a natural scan dataset.

`*-native-text-draft.txt` contains PyMuPDF 2.1 output using `Page.get_text('text', sort=True)`. These are draft transcriptions for inspection, not human-verified gold references. Do not report CER/WER against them as final ground truth until a person checks the extracted text against the source pages and locks normalization/tokenization.

## Rights and exclusions

The book license is non-commercial and explicitly has exceptions. The Image Credits page lists cover images credited to third parties, and the PDF includes body “Media Attributions” labels. The chosen pages showed no embedded raster images and no image/figure attribution on-page; the selected raster derivatives and draft text are attributed under the book-level CC BY-NC 4.0 notice. The cover, H5P assets, and every page with an unreviewed media attribution are excluded. This is an educational, non-commercial research sample; do not reuse these artifacts commercially.

Attribution: “Basic Vietnamese” by Tung Hoang, © 2023, Michigan State University Libraries Open Books; licensed CC BY-NC 4.0 except where otherwise noted. Changes: selected pages 66 and 109 were rasterized from the digital PDF at 300 DPI; native text was extracted as an unreviewed draft. Source: https://openbooks.lib.msu.edu/vietnamese/.

## Current gate

Two pages are enough to inspect the source and establish artifact/provenance format. They do **not** satisfy AC-P05 (20–30 checked pages including difficult scans), do not represent the full book, and do not validate OCR. No OCR or benchmark has been run.
