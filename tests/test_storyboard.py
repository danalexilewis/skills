import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RENDER = ROOT / "skills/storyboard/scripts/render.py"
RUN = ROOT / "skills/storyboard-e2e/scripts/run.mjs"


@unittest.skipUnless(importlib.util.find_spec("PIL"), "renderer requires Pillow")
class RenderStoryboardTests(unittest.TestCase):
    def setUp(self):
        from PIL import Image

        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.manifest = self.directory / "manifest.json"
        self.output = self.directory / "sheet.png"
        Image.new("RGB", (320, 200), "white").save(self.directory / "source.png")

    def run_render(self, steps, output=None):
        self.manifest.write_text(json.dumps({"version": 1, "title": "Sequence", "steps": steps}))
        return subprocess.run([sys.executable, RENDER, self.manifest, output or self.output],
                              capture_output=True, text=True, check=False)

    def test_mixed_sequence_draws_click_and_result_and_preserves_source(self):
        from PIL import Image

        source = self.directory / "source.png"
        original = hashlib.sha256(source.read_bytes()).digest()
        frame = {"file": source.name, "box": {"x": 40, "y": 20, "width": 80, "height": 40}}
        steps = [
            {"frame": {"file": source.name}, "caption": "Start"},
            {"before": frame, "after": frame, "point": {"x": 60, "y": 30},
             "action": "Choose an option", "consequence": "The option is selected"},
        ]
        result = self.run_render(steps)
        self.assertEqual(result.returncode, 0, result.stderr)
        with Image.open(self.output) as image:
            colors = set(image.get_flattened_data() if hasattr(image, 'get_flattened_data') else image.getdata())
            self.assertIn((189, 67, 25), colors)
            self.assertIn((0, 119, 94), colors)
        self.assertEqual(original, hashlib.sha256(source.read_bytes()).digest())
        first_sheet = self.output.read_bytes()
        self.assertEqual(self.run_render(steps).returncode, 0)
        self.assertEqual(first_sheet, self.output.read_bytes())

    def test_rejects_overwrite_and_incorrect_pointer(self):
        frame = {"file": "source.png", "box": {"x": 40, "y": 20, "width": 80, "height": 40}}
        result = self.run_render([{"frame": frame, "caption": "Frame"}], self.directory / "source.png")
        self.assertIn("output must differ", result.stderr)
        result = self.run_render([{"before": frame, "after": frame, "point": {"x": 200, "y": 30},
                                   "action": "Choose", "consequence": "Selected"}])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("click point must fit", result.stderr)
        self.assertFalse(self.output.exists())


@unittest.skipUnless(shutil.which("node"), "runner requires Node.js")
class RunStoryboardTests(unittest.TestCase):
    def test_passes_scope_and_skips_render_when_playwright_fails(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        package = directory / "node_modules/@playwright/test"
        package.mkdir(parents=True)
        (package / "package.json").write_text('{"exports":{"./cli":"./cli.cjs"}}')
        (package / "cli.cjs").write_text("""
const {writeFileSync} = require("node:fs");
writeFileSync("invocation.json", JSON.stringify({
  args: process.argv.slice(2), capture: process.env.STORYBOARD_CAPTURE
}));
process.exit(7);
""")
        result = subprocess.run(["node", RUN, "journey.spec.ts", "--renderer", "absent.py"],
                                cwd=directory, capture_output=True, text=True)
        self.assertEqual(result.returncode, 7)
        invocation = json.loads((directory / "invocation.json").read_text())
        self.assertEqual(invocation["args"][:5],
                         ["test", "journey.spec.ts", "--grep", "@storyboard", "--output"])
        self.assertEqual(invocation["capture"], "1")
        self.assertNotIn("absent.py", result.stderr)
