---
name: storyboard-e2e
description: Set up or run annotated end-to-end test storyboards for review and PR evidence. Capture real interactions and asserted UI results.
---

# E2E storyboard

1. Check the repo's test and artifact conventions. Reuse its storyboard helper and command when present. If adding capture to Playwright, use the [portable setup](references/playwright.md). With a different runner, preserve its normal actions and assertions and export the captured frames to the [storyboard format](../storyboard/references/manifest.md).
2. Choose a representative flow with synthetic data. Capture before each meaningful click and after an assertion observes the visible outcome. Use specific action and consequence captions. Include separate assertions for disappearance, state changes, navigation, or persistence where the image alone cannot establish the outcome.
3. Run the targeted test with capture enabled. Use its successful run for published evidence and inspect the click positions, captions, and result frames. If it fails, inspect the partial frames and test output, fix what the evidence supports, then rerun.
4. Embed the sheet with a short caption in the authorized PR update using a durable image URL accessible to reviewers. Include the tested revision, command, and scope of verification. Keep raw frames and manifests where the project stores test artifacts.

Use `storyboard` for the general renderer when the repo has no renderer. Keep test actions and assertions in the repo. When feedback generalizes across projects, improve the capture helper or the companion renderer and verify the change on a representative flow.
