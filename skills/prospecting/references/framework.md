# One operation, one decision, one version

The portable handoff uses UTF-8 JSON. Open the [fictional framework](visit.json) and [completed assessment](review.json) for shape only. Build fresh measures from the operator's choices. Save working data outside installed skills, in the agreed location. A qualitative decision can use gates alone. Do not force meaningful trade-offs into a score when the team cannot justify them.

## Framework

- Give the operation a stable string `id`, a string `version`, and `status` of `trial` or `adopted`. Change version for any rule or status change. Capture the actual `decision`, observable `outcome`, `horizon` and `review` point in non-empty sentences.
- `groups` maps names to a positive `weight` and `criteria`. Each globally unique criterion has a positive `weight` within its group and two or more named `levels`. Use relative weights from 0.0001 to 100. One group with weight 1 suffices when no grouping helps.
- Each level has distinct `points` from 0 to 5, a concrete `anchor` describing observable evidence and a non-empty `proof` list of required evidence keys. Higher means stronger fit. Choose only as many anchors as people can distinguish. Give the same evidence one job. Test whether a single emphatic claim could accidentally earn the maximum.
- `minimum_coverage` is the agreed percentage of assessed weight needed to report a total, from 0 to 100. `gates` maps prerequisite names to the specific action to hold if unknown or unmet. Either gates or groups may be empty, never both. A high total cannot override an action limit.

## Run and audit

Use the companion Prospecting tool's `--template` command with the finished framework. It fills `framework`, `version` and `sha256` from canonical JSON. Keep them unchanged. Use a unique `review_id`, stable `prospect_id` and ISO date `as_of`. Each criterion must appear in `ratings`. Supply the exact level name, `why` it fits, and `evidence` mapping every required proof key to a dated source or reference. Each gate is null or an object with boolean `met` and a `source`. Use null for unknown ratings and gates, including failed lookups. Document the missing facts separately. Zero means evidence meets a zero anchor.

Calculate each group as the weighted mean of assessed criteria. Coverage is the group-weighted mean of the fractions of assessed weight, expressed as a percentage. Suppress the total if any group has no evidence or coverage falls below the agreed limit. Otherwise take the weighted mean across groups before rounding to two decimals. Report blocked and unknown actions independently. In the example the workshop earns 5/5 and dispatch is still on hold. A different operation can choose entirely different criteria, evidence, limits and weights.

Retain the completed input, full versioned framework and output for replay. Changing a label, weight or anchor changes the fingerprint. Reassess on a fresh template with a new ID. Do not relabel old observations or silently replace the original prediction.

From the Prospecting directory, try `python3 scripts/prospect.py references/visit.json references/review.json`. No network, dependencies or file writes are required.
