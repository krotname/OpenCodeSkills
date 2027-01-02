"""Convert one trusted document in a fresh directory and validate the PDF."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile


def render(source, output_dir, pages, soffice="soffice", qpdf="qpdf"):
    source = Path(source).resolve(strict=True)
    if not source.is_file() or source.suffix.lower() not in {
        ".odt", ".fodt", ".doc", ".docx", ".ods", ".xls", ".xlsx", ".odp", ".ppt", ".pptx"
    }:
        raise ValueError("expected an office document")
    if pages < 1:
        raise ValueError("expected a positive page count")
    root = Path(output_dir).resolve()
    root.mkdir(parents=True, exist_ok=True)
    job = Path(tempfile.mkdtemp(dir=root, prefix="render-"))
    print(f"Job: {job}", file=sys.stderr)
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([
            soffice, "-env:UserInstallation=" + Path(profile).resolve().as_uri(),
            "--headless", "--convert-to", "pdf", "--outdir", str(job), str(source)
        ], check=True, timeout=120, stdout=sys.stderr)
    pdf = job / (source.stem + ".pdf")
    if not pdf.is_file() or pdf.is_symlink() or not pdf.stat().st_size:
        raise ValueError("converter produced no regular non-empty PDF")
    subprocess.run([qpdf, "--check", str(pdf)], check=True, timeout=60, stdout=sys.stderr)
    count = int(subprocess.check_output([qpdf, "--show-npages", str(pdf)], timeout=60))
    if count != pages:
        raise ValueError(f"expected {pages} pages, found {count}")
    return pdf, count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--pages", type=int, required=True)
    parser.add_argument("--soffice", default="soffice")
    parser.add_argument("--qpdf", default="qpdf")
    args = parser.parse_args()
    try:
        path, total = render(args.source, args.output_dir, args.pages, args.soffice, args.qpdf)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.error(str(error))
    print(f"{path} ({total} pages)")
