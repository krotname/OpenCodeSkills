---
name: archive-source-documents
description: Capture a sequence of original document scans and audit a local folder for missing, repeated or unexpected files before OCR or archival handoff.
---

# Reconcile scans with a source

1. Read the source inventory first. Record its stable reference, access date, expected sequence and original page labels, including inserts and blank versos. Keep the catalog card separate from the scans.
2. Save the original files in a dedicated flat directory. Put OCR, crops and assembled PDFs elsewhere. Compare the resolution and visible page labels against the source viewer.
3. Make a UTF-8 CSV with columns `page,file` in expected order. Use a unique label for each physical side. Derive this list from the source inventory, since a local listing would hide missing pages.
4. Run the audit from this skill folder. It checks filenames and common file signatures, streams SHA-256 and flags reused content. Exit 0 means the inventory matches these checks, 1 means inspect findings, and 2 indicates invalid input.
5. Resolve each finding against the original. Identical blank backs may be intentional. Open each scan, check orientation and edges, then cite the label supporting each transcription. Report expected, present, visually verified and unresolved counts separately.

## Reproduce a gap with Python 3.10+

```sh
python scripts/audit.py examples/expected.csv examples/scans
```

The two synthetic SVGs stand in for a cover and a signed page. Expect `missing: 1v`. For an actual collection, compare the visible content as well. A format signature alone cannot prove that an image decodes or depicts the right page.
