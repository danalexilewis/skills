import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1] / "skills"
SKILL = ROOT / "prospecting"
TOOL = SKILL / "scripts" / "prospect.py"
SPEC = importlib.util.spec_from_file_location("prospect", TOOL)
p = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(p)


class ProspectingTests(unittest.TestCase):
    def setUp(self):
        self.f = p.read(SKILL / "references/visit.json")
        self.r = p.read(SKILL / "references/review.json")

    def test_setup_handoff_and_cli(self):
        for name in ["review.json", "visit.json"]:
            self.assertEqual(p.read(ROOT / "prospecting-setup/references" / name),
                             p.read(SKILL / "references" / name))
        example = "references/visit.json"
        for arg in ["--template", "references/review.json"]:
            result = subprocess.run([sys.executable, str(TOOL), example, arg], cwd=SKILL,
                                    check=True, capture_output=True, text=True)
            self.assertEqual(json.loads(result.stdout)["sha256"], self.r["sha256"])
        bad = subprocess.run([sys.executable, str(TOOL), example, example], cwd=SKILL,
                             capture_output=True, text=True)
        self.assertEqual(bad.returncode, 2)
        self.assertFalse(bad.stdout)

    def test_even_maximum_does_not_waive_prerequisites(self):
        for met, state in [(None, "unknown"), (False, "blocked"), (True, None)]:
            if met is not None:
                self.r["gates"]["slot"] = {"met": met, "source": "supervisor note"}
            result = p.assess(self.f, self.r)
            self.assertEqual(result["score"], 5)
            self.assertEqual(result["action_limits"].get("slot", {}).get("state"), state)

    def test_reject_stale_or_mismatched_review(self):
        for field, value in [("as_of", "2026-02-30"), ("version", "2"), ("review_id", ""),
                             ("framework", "other"), ("gates", {}), ("ratings", {})]:
            with self.assertRaises(ValueError):
                p.assess(self.f, {**self.r, field: value})
        self.f["decision"] = "A new question"
        with self.assertRaises(ValueError):
            p.assess(self.f, self.r)

    def test_reject_missing_proof_and_bad_levels(self):
        for field, value in [("level", "unknown"), ("why", ""), ("evidence", {"inventory": "A"})]:
            bad = copy.deepcopy(self.r)
            bad["ratings"]["compatible_units"][field] = value
            with self.assertRaises(ValueError):
                p.assess(self.f, bad)

    def test_unknown_and_observed_zero_are_distinct(self):
        self.r["ratings"]["compatible_units"] = None
        self.assertIsNone(p.assess(self.f, self.r)["score"])
        self.r["ratings"]["compatible_units"] = {"level": "none", "why": "none fits",
                                                  "evidence": {"inventory": "site list"}}
        self.assertEqual(p.assess(self.f, self.r)["score"], 0)

    def test_coverage_weights_and_empty_group(self):
        group = self.f["groups"]["visit_value"]
        metric = group["criteria"]["compatible_units"]
        group["criteria"]["distance"] = {**metric, "weight": 3}
        self.f["groups"]["other"] = {"weight": 3, "criteria": {"cost": metric}}
        old = self.r["ratings"]["compatible_units"]
        self.r.update(sha256=p.template(self.f)["sha256"])
        self.r["ratings"].update(distance=None, cost={"level": "one", "why": "sample",
                                                       "evidence": {"inventory": "list"}})
        result = p.assess(self.f, self.r)
        self.assertEqual(result["coverage_pct"], 81.25)
        self.assertIsNone(result["score"])
        self.f["minimum_coverage"] = 80
        self.r.update(sha256=p.template(self.f)["sha256"])
        self.assertEqual(p.assess(self.f, self.r)["score"], 2)
        self.r["ratings"].update(compatible_units=None, cost=old)
        self.f["minimum_coverage"] = 0
        self.r.update(sha256=p.template(self.f)["sha256"])
        self.assertIsNone(p.assess(self.f, self.r)["score"])

    def test_no_numbers_and_batch_integrity(self):
        self.f["groups"] = {}
        self.r.update(sha256=p.template(self.f)["sha256"], ratings={})
        self.assertEqual(p.assess(self.f, self.r)["basis"], "gates_only")
        self.assertEqual(len(p.run(self.f, [self.r, {**self.r, "review_id": "B"}])), 2)
        with self.assertRaises(ValueError):
            p.run(self.f, [self.r, self.r])

    def test_bad_rules(self):
        for value in [0, -1, True, float("nan")]:
            self.f["groups"]["visit_value"]["weight"] = value
            with self.assertRaises(ValueError):
                p.template(self.f)
