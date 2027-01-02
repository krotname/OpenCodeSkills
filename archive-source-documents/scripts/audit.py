"""Audit an ordered inventory against one directory of scans."""
import argparse
import csv
import hashlib
from pathlib import Path

MAGIC = {
    ".jpg": (b"\xff\xd8\xff",), ".png": (b"\x89PNG\r\n\x1a\n",),
    ".pdf": (b"%PDF-",), ".tif": (b"II*\x00", b"MM\x00*"),
    ".svg": (b"<svg ", b"<svg>"),
}
MAGIC[".jpeg"] = MAGIC[".jpg"]
MAGIC[".tiff"] = MAGIC[".tif"]


def audit(inventory, directory):
    expected, pages = {}, set()
    with open(inventory, encoding="utf-8-sig", newline="") as handle:
        rows = csv.reader(handle, strict=True)
        if next(rows, []) != ["page", "file"]:
            raise ValueError("expected page,file header")
        for page, name in rows:
            if (not page.strip() or page in pages or not name.strip()
                    or name in expected or "/" in name or "\\" in name or name in (".", "..")):
                raise ValueError("use unique page labels and unique flat filenames")
            expected[name] = page
            pages.add(page)
    if not expected:
        raise ValueError("empty inventory")
    actual = {p.name: p for p in Path(directory).iterdir()}
    issues, hashes = [], {}
    for name, page in expected.items():
        path = actual.pop(name, None)
        if path is None:
            issues.append(f"missing: {page}")
            continue
        if path.is_symlink() or not path.is_file():
            issues.append(f"expected regular file: {page}")
            continue
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            head = handle.read(512)
            signatures = MAGIC.get(path.suffix.lower())
            if not signatures or not head.startswith(signatures):
                issues.append(f"unsupported or mismatched format: {page}")
            digest.update(head)
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        earlier = hashes.setdefault(digest.digest(), page)
        if earlier != page:
            issues.append(f"identical bytes: {earlier}, {page}")
    issues.extend(f"unexpected: {name}" for name in sorted(actual))
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory")
    parser.add_argument("directory")
    args = parser.parse_args()
    try:
        findings = audit(args.inventory, args.directory)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    for finding in findings:
        print(finding)
    if not findings:
        print("OK: inventory matched")
    raise SystemExit(int(bool(findings)))
