---
name: storyboard
description: Compose existing screenshots, photos, or illustrations into an annotated storyboard PNG. Use for visual sequences, walkthroughs, or review-ready before-and-after sheets.
---

# Storyboard

1. Identify the intended reader and sequence. Select the frames that explain the change. Caption each with a concrete action, observation, or event. Use pairs when readers need to compare an action with its consequence.
2. Describe the frames in a manifest and render with `python3 <skill-dir>/scripts/render.py manifest.json storyboard.png`. See [manifest and rendering](references/manifest.md) for setup, single frames, pairs, and annotation coordinates.
3. Open the full-resolution PNG. Check reading order, legibility, crops, and alignment of annotations. Revise the manifest and render again. Keep original images available when fine details matter.
4. Deliver the PNG and optionally the manifest for revision. For PRs, use a durable image URL accessible to reviewers and follow the repo's publishing workflow.

Only mark something as a recorded click or a verified result when the source supports that claim. When new feedback arrives, distinguish a change for this image from a repeatable improvement to the renderer or guidance. Apply reusable improvements with a small example that demonstrates the issue.
