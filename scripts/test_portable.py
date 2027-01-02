"""Offline examples and failure cases. No desktop applications required."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry-manager"
ARCHIVE = ROOT / "archive-source-documents"
OFFICE = ROOT / "use-libreoffice"


def helper(folder, name):
    spec = importlib.util.spec_from_file_location(name, folder / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = helper(REGISTRY, "check_edit").check
audit = helper(ARCHIVE, "audit").audit
render = helper(OFFICE, "render").render


class Portable(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_expected_edit(self):
        before, after = [REGISTRY / "examples" / f"{s}.csv" for s in ("before", "after")]
        check(before, after, "id", "007", "status", "draft", "ready")
        for target, old in (("7", "draft"), ("007", "invalid")):
            with self.assertRaises(ValueError):
                check(before, after, "id", target, "status", old, "ready")

    def test_other_edits(self):
        source, candidate = self.root / "a", self.root / "b"
        for extra in ("id;v\n", "2;b\n", "1;x\n", "2;x;y\n", ""):
            source.write_text("id;v\n1;a\n2;x\n", encoding="utf-8-sig")
            candidate.write_text("id;v\n1;b\n" + extra, encoding="utf-8")
            with self.assertRaises(ValueError):
                check(source, candidate, "id", "1", "v", "a", "b", ";")

    def test_large_registry(self):
        source, candidate = self.root / "a", self.root / "b"
        text = "id;v\n" + "".join(f"{i};x\n" for i in range(50000))
        source.write_text(text, encoding="utf-8-sig")
        candidate.write_text(text[:-2] + "y\n", encoding="utf-8")
        check(source, candidate, "id", "49999", "v", "x", "y", ";")

    def test_inventory(self):
        base = ARCHIVE / "examples"
        expected = base / "expected.csv"
        self.assertEqual(audit(expected, base / "scans"), ["missing: 1v"])
        for path in (base / "scans").iterdir():
            (self.root / path.name).write_bytes(path.read_bytes())
        back = self.root / "back.svg"
        back.write_bytes(b"<svg></svg>")
        self.assertEqual(audit(expected, self.root), [])
        back.write_bytes((self.root / "cover.svg").read_bytes())
        self.assertEqual(audit(expected, self.root), ["identical bytes: 1r, 1v"])
        back.write_bytes(b"<html>login</html>")
        (self.root / "extra").touch()
        self.assertEqual(audit(expected, self.root),
                         ["unsupported or mismatched format: 1v", "unexpected: extra"])

    def test_invalid_inventory(self):
        manifest = self.root / "list.csv"
        for body in ("", "a,../x\n", "a,x\nb,x\n", "a,x\na,y\n"):
            manifest.write_text("page,file\n" + body, encoding="utf-8")
            with self.assertRaises(ValueError):
                audit(manifest, self.root)

    def test_stale_pdf(self):
        (self.root / "sample.pdf").write_bytes(b"old")
        with patch.object(subprocess, "run"), self.assertRaisesRegex(ValueError, "no regular"):
            render(OFFICE / "examples/sample.fodt", self.root, 1)

    def test_page_count(self):
        def invoke(command, **options):
            if command[0] == "soffice":
                self.assertIn("-env:UserInstallation=file:", command[1])
                (Path(command[-2]) / "sample.pdf").write_bytes(b"fixture")
            else:
                self.assertEqual(command[1], "--check")
            self.assertTrue(options["check"])

        with patch.object(subprocess, "run", side_effect=invoke), patch.object(
            subprocess, "check_output", return_value=b"1"
        ):
            source = OFFICE / "examples/sample.fodt"
            self.assertEqual(render(source, self.root, 1)[1], 1)
            with self.assertRaisesRegex(ValueError, "found 1"):
                render(source, self.root, 2)


if __name__ == "__main__":
    unittest.main()
