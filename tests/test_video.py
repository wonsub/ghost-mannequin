"""Exercise the video CLI using a short local clip with a cut at two seconds."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "skills" / "ghost-mannequin" / "scripts" / "video_frames.py"


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg and ffprobe")
class VideoChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.video = Path(temp.name) / "착장 test.mp4"
        scenes = ("color=red:s=64x64:r=10:d=2[a];color=blue:s=64x64:r=10:d=2[b];"
                  "[a][b]concat=n=2:v=1:a=0")
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", scenes,
                        "-c:v", "mpeg4", cls.video], check=True, timeout=30)

    def setUp(self):
        self.out = self.video.parent / self._testMethodName

    def invoke(self, *args):
        return subprocess.run([sys.executable, "-X", "utf8", CLI, self.video, self.out, *args],
                              capture_output=True, timeout=30)

    def extract(self, *args):
        result = self.invoke(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        frames = json.loads((self.out / "manifest.json").read_text(encoding="utf-8"))["frames"]
        self.assertCountEqual([f["file"] for f in frames], [p.name for p in self.out.glob("*.png")])
        return frames

    def assert_colors(self, frames, channels):
        self.assertEqual(len(frames), len(channels))
        for frame, channel in zip(frames, channels):
            rgb = subprocess.check_output(["ffmpeg", "-v", "error", "-i", self.out / frame["file"],
                                           "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], timeout=10)
            self.assertGreater(rgb[channel], 230)
            self.assertLess(rgb[2 - channel], 25)

    def test_at_matches_requested_times_and_scene_colors(self):
        frames = self.extract("--at", "0.5", "00:00:03.500")
        self.assertEqual([f["seconds"] for f in frames], [0.5, 3.5])
        self.assert_colors(frames, [0, 2])

    def test_sample_interval(self):
        frames = self.extract("--start", "00:01", "--end", "3", "--count", "3")
        a, b, c = [f["seconds"] for f in frames]
        self.assertTrue(1 <= a < b < c <= 3)
        self.assertAlmostEqual(b - a, c - b, delta=0.002)

    def test_visible_frame_immediately_before_cut_and_end(self):
        frames = self.extract("--at", "1.99", "2", "3.99")
        self.assert_colors(frames, [0, 2, 2])

    def test_existing_directory_preserved(self):
        self.out.mkdir()
        manifest = self.out / "manifest.json"
        manifest.write_bytes(b"keep")
        self.assertNotEqual(self.invoke("--at", "1").returncode, 0)
        self.assertEqual(manifest.read_bytes(), b"keep")
        self.assertEqual(list(self.out.iterdir()), [manifest])

    def test_reject_invalid_times_and_conflicting_modes(self):
        for i, args in enumerate([("--at", "-1"), ("--at", "5"), ("--at", "bad"),
                                  ("--start", "2", "--end", "1"), ("--at", "1", "--count", "2")]):
            with self.subTest(args=args):
                self.out = self.video.parent / f"invalid-{i}"
                self.assertNotEqual(self.invoke(*args).returncode, 0)
                self.assertFalse(list(self.out.glob("*.png")))
