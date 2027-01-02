---
name: use-libreoffice
description: Render a trusted office document to PDF with a fresh LibreOffice profile and verify the produced file and expected page count before visual review.
---

# Check an office render

1. Confirm the source revision, target page size, expected page count and fonts. Use an installed LibreOffice CLI and qpdf. A temporary profile separates jobs from an open desktop session. It provides no sandbox for untrusted input.
2. Run this example from the skill folder using Python 3.10+. On Windows, point `--soffice` at the installed `soffice.com` if needed. Both executables can be supplied by absolute path.

```sh
python scripts/render.py examples/sample.fodt --pages 1 --output-dir review
```

3. Read the new PDF path and observed count from stdout. Each invocation creates a new subdirectory, so an old PDF cannot pass for the current result. Exit 0 confirms conversion, qpdf structure and page count. On failure, inspect stderr and the reported job directory before retrying.
4. Open every page at readable scale. In the sample, check that “Field report” and “End of sample” appear together. For real documents check the first and last lines, margins, fonts, wrapping, tables and blank pages against the source.
5. Report structural checks and visual findings separately. Repeat the checks after any layout or signature change and deliver the reviewed PDF.
