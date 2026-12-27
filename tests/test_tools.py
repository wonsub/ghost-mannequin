"""Offline behavior tests. Run with python -m unittest discover -s tests."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "ghost-mannequin" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from check_alpha import components, inspect_alpha


class SilhouetteChecks(unittest.TestCase):
    def test_diagonal_is_connected_but_rows_cannot_wrap(self):
        self.assertEqual(components(bytes([255, 0, 0, 255]), 2), (2, 0))
        self.assertEqual(components(bytes([0, 0, 255, 255, 0, 0]), 3), (1, 1))

    def test_faint_bridge_and_detached_piece(self):
        mask = bytearray(30 * 30)
        for y in [*range(2, 9), *range(18, 25)]:
            mask[y * 30 + 10:y * 30 + 15] = bytes([255]) * 5
        for y in range(9, 18):
            mask[y * 30 + 12] = 40
        self.assertEqual(components(mask, 30), (35, 35))
        self.assertTrue(inspect_alpha(mask, 30)[1])
        self.assertEqual(inspect_alpha(mask, 30, threshold=30)[1], [])

    def test_empty_opaque_and_clipped(self):
        for alpha in (bytes(900), bytes([255]) * 900, bytes([255]) * 30 + bytes(870)):
            self.assertTrue(inspect_alpha(alpha, 30)[1])


class ArchiveChecks(unittest.TestCase):
    def unpack(self, root, names, *options):
        archive = root / "input.zip"
        with zipfile.ZipFile(archive, "w") as zf:
            for name in names:
                zf.writestr(name, b"fixture")
        return subprocess.run(
            [sys.executable, "-X", "utf8", SCRIPTS / "unpack_inputs.py", archive, root / "out", *options],
            capture_output=True, check=False,
        )

    def test_nested_names_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            names = ["의상/01.PNG", "notes.txt", "__MACOSX/._1.jpg", "다른/01.PNG"]
            self.assertEqual(self.unpack(root, names).returncode, 0)
            out = root / "out"
            files = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
            self.assertEqual(files, {names[0], names[-1]})
            self.assertNotEqual(self.unpack(root, ["next.png"]).returncode, 0)
            self.assertFalse((out / "next.png").exists())

    def test_video_requires_explicit_option(self):
        for options in ([], ["--include-videos"]):
            with self.subTest(options=options), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.assertEqual(self.unpack(root, ["still.png", "장면.MP4"], *options).returncode, 0)
                self.assertEqual((root / "out" / "장면.MP4").exists(), bool(options))

    def test_unsafe_paths_and_aliases_rejected_before_extraction(self):
        for name in ("../outside.png", "LOOK.PNG", "look.png/nested.png", "NUL.jpg"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.assertNotEqual(self.unpack(root, ["look.png", name]).returncode, 0)
                self.assertFalse((root / "out").exists())
                self.assertFalse((root / "outside.png").exists())
