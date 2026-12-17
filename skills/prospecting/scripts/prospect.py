#!/usr/bin/env python3
"""Assess locally supplied prospect evidence against a versioned framework."""
import argparse
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def number(value, low, high):
    require(type(value) in (int, float) and low <= value <= high,
            f"Expected a number between {low} and {high}")
    return Decimal(str(value))


def exact(obj, fields, name):
    require(isinstance(obj, dict) and set(obj) == set(fields),
            f"Check {name} fields, expected {sorted(fields)}")


def named(items, name):
    require(isinstance(items, dict) and all(text(key) for key in items),
            f"Invalid {name}")
    return items.items()


def validate(f):
    exact(f, "id version decision outcome horizon review status minimum_coverage groups gates".split(), "framework")
    for key in ("id", "version", "decision", "outcome", "horizon", "review"):
        require(text(f[key]), f"Missing {key}")
    require(f["status"] in ("trial", "adopted"), "Invalid status")
    number(f["minimum_coverage"], 0, 100)
    for key, rule in named(f["gates"], "gates"):
        require(text(rule), f"Specify the action limited by {key}")
    keys = []
    for name, group in named(f["groups"], "groups"):
        exact(group, ["weight", "criteria"], name)
        number(group["weight"], 0.0001, 100)
        require(group["criteria"], f"No criteria for {name}")
        for key, spec in named(group["criteria"], "criteria"):
            require(key not in keys, f"Duplicate criterion {key}")
            keys.append(key)
            exact(spec, ["weight", "levels"], key)
            number(spec["weight"], 0.0001, 100)
            scores = set()
            for label, level in named(spec["levels"], "levels"):
                exact(level, ["points", "anchor", "proof"], label)
                points = number(level["points"], 0, 5)
                require(points not in scores and text(level["anchor"]), f"Ambiguous level {key}/{label}")
                scores.add(points)
                proof = level["proof"]
                require(isinstance(proof, list) and proof and all(text(p) for p in proof)
                        and len(proof) == len(set(proof)), f"Invalid proof keys for {label}")
            require(len(scores) >= 2, f"Need contrasting anchors for {key}")
    require(keys or f["gates"], "Define measures or prerequisites")
    return keys


def template(f):
    keys = validate(f)
    digest = hashlib.sha256(json.dumps(f, sort_keys=True, separators=(',', ':'),
                                       allow_nan=False).encode()).hexdigest()
    return {"framework": f["id"], "version": f["version"], "sha256": digest,
            "review_id": "", "prospect_id": "", "as_of": "",
            "ratings": dict.fromkeys(keys), "gates": dict.fromkeys(f["gates"])}


def display(value):
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def assess(f, case):
    spec = template(f)
    exact(case, spec, "review")
    for k in ("framework", "version", "sha256"):
        require(case[k] == spec[k], f"Framework mismatch on {k}")
    for k in ("review_id", "prospect_id", "as_of"):
        require(text(case[k]), f"Missing {k}")
    require(date.fromisoformat(case["as_of"]).isoformat() == case["as_of"], "Use YYYY-MM-DD")
    for k in ("ratings", "gates"):
        exact(case[k], spec[k], k)
    limits = {}
    for key, item in case["gates"].items():
        if item is None:
            limits[key] = {"state": "unknown", "action": f["gates"][key]}
            continue
        exact(item, ["met", "source"], key)
        require(type(item["met"]) is bool and text(item["source"]), f"Invalid gate {key}")
        if not item["met"]:
            limits[key] = {"state": "blocked", "action": f["gates"][key]}
    total = coverage = mass = Decimal(0)
    groups, gaps = {}, []
    for name, group in f["groups"].items():
        weight = Decimal(str(group["weight"]))
        mass += weight
        earned = known = possible = Decimal(0)
        for key, criterion in group["criteria"].items():
            w = Decimal(str(criterion["weight"]))
            possible += w
            rating = case["ratings"][key]
            if rating is None:
                gaps.append(key)
                continue
            exact(rating, ["level", "why", "evidence"], key)
            label = rating["level"]
            require(text(label) and label in criterion["levels"] and text(rating["why"]),
                    f"Invalid rating for {key}")
            level = criterion["levels"][label]
            exact(rating["evidence"], level["proof"], f"{key} evidence")
            require(all(text(v) for v in rating["evidence"].values()), f"Missing source for {key}")
            known += w
            earned += w * Decimal(str(level["points"]))
        coverage += weight * known / possible
        groups[name] = display(earned / known) if known else None
        if known:
            total += weight * earned / known
    pct = 100 * coverage / mass if mass else None
    complete = bool(mass) and None not in groups.values() and pct >= Decimal(str(f["minimum_coverage"]))
    return {**case, "status": f["status"], "decision": f["decision"], "groups": groups,
            "coverage_pct": display(pct) if mass else None,
            "score": display(total / mass) if complete else None, "unknown": gaps,
            "action_limits": limits,
            "basis": "gates_only" if not mass else "scored" if complete else "insufficient_evidence"}


def run(f, data):
    if isinstance(data, list):
        require(data, "Empty batch")
        results = [assess(f, case) for case in data]
        require(len(set(r["review_id"] for r in results)) == len(results), "Duplicate review ID")
        return results
    return assess(f, data)


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), "Repeated JSON key")
    return dict(pairs)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("framework")
    parser.add_argument("review", nargs="?")
    parser.add_argument("--template", action="store_true")
    args = parser.parse_args()
    if args.template == bool(args.review):
        parser.error("Choose --template or a review file")
    try:
        f = read(args.framework)
        result = template(f) if args.template else run(f, read(args.review))
        print(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, TypeError) as error:
        parser.exit(2, f"Invalid input: {error}\n")


if __name__ == "__main__":
    main()
