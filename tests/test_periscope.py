"""Deterministic tests for Periscope's optional archival helper."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/periscope/scripts/render_checkpoint.py"
spec = importlib.util.spec_from_file_location("render_checkpoint", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

EXAMPLE = {
    "anchor": "Understand why the signup flow fails",
    "route": "Interviews -> mockup -> new platform proposal",
    "discovery": "Mockup exposes missing error recovery",
    "bearing": "adjacent",
    "bearing_reason": "The platform may be unnecessary",
    "next_move": "Test the failure on the current flow",
    "options": ["Continue platform exploration", "Park the platform idea"],
}


class CheckpointTests(unittest.TestCase):
    def test_render_complete(self):
        out = module.render(EXAMPLE)
        self.assertIn("**Anchor:** Understand why", out)
        self.assertIn("**Bearing:** adjacent", out)
        self.assertIn("- Park the platform idea", out)
        self.assertNotIn("2026-", out)  # no invented date

    def test_missing_goal_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            module.render({**EXAMPLE, "anchor": ""})

    def test_bad_bearing_rejected(self):
        with self.assertRaisesRegex(ValueError, "bearing"):
            module.render({**EXAMPLE, "bearing": "all good"})

    def test_unexpected_field_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            module.render({**EXAMPLE, "operator_email": "private@example.com"})

    def test_cli_no_side_effect_by_default(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "checkpoint.json"
            path.write_text(json.dumps(EXAMPLE))
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("**Next move:** Test", result.stdout)
            self.assertEqual(sorted(p.name for p in Path(temp).iterdir()), ["checkpoint.json"])

    def test_cli_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            inp, out = Path(temp) / "input.json", Path(temp) / "report.md"
            inp.write_text(json.dumps(EXAMPLE))
            out.write_text("existing")
            result = subprocess.run([sys.executable, str(SCRIPT), str(inp), "--output", str(out)], text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(out.read_text(), "existing")

    def test_cli_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.json"
            path.write_text("{")
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], text=True, capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("rejected", result.stderr)


if __name__ == "__main__":
    unittest.main()
