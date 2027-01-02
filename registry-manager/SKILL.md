---
name: registry-manager
description: Verify a single field correction in a CSV registry by stable ID. Use when editing one record or reviewing a proposed CSV patch for unrelated changes.
---

# Verify a registry correction

1. Locate the authoritative CSV and identify its dialect, unique key and generated indexes. Read the record and agree on the exact old and new values as strings. Preserve leading zeros.
2. Prepare a separate candidate. Re-read the live source by key before saving. If it changed, reconcile the edit with the current revision.
3. Run the check below from this skill directory. It accepts UTF-8 with or without a BOM and compares parsed fields, including embedded line breaks. It checks row order, headers, key uniqueness and exactly one expected change. Review the raw diff separately for formatting.
4. Apply the approved candidate through the project's normal revision check. Regenerate affected indexes and read the record back from both source and index. Report the ID, field, observed result and any remaining discrepancy.

## Try it with Python 3.10+

```sh
python scripts/check_edit.py examples/before.csv examples/after.csv --key id --id 007 --field status --old draft --new ready
```

Expect `OK: one field changed`. Change `--old` to `ready` to see a stale edit fail. Add `--delimiter ";"` for semicolon-separated input.
