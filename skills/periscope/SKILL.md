---
name: periscope
description: Reconnect a branching conversation, exploratory rabbit hole, research project, or implementation effort to its original purpose. Use when someone asks for a "periscope", "zoom out", "big-picture check", or "are we still on track?"; also offer a brief unsolicited perspective check at meaningful goal changes, before a costly new build, or when multiple tangents obscure the intended outcome. Preserve useful discoveries without turning reflection into a gate.
---

# Periscope

Surface just enough to restore perspective, then return agency to the operator. Do not interrupt exploration simply because it is exploratory.

## Do the move

1. **Find the anchor.** Recover the earliest relevant objective or question, rather than treating the latest task as the goal. Use the actual conversation and accessible project context; if the anchor is uncertain, label it as inferred. Never invent a settled objective.
2. **Trace the route.** In one short line, show the major moves that led here. Name a genuine change of direction without calling it failure.
3. **Identify the gain.** Distinguish discoveries, demonstrated outcomes and still-untested hypotheses. Note any durable artifact or decision worth preserving; do not silently save or publish it.
4. **Establish bearing.** Describe the current path as **on course**, **adjacent**, **tangent** or **proposed pivot**, with a short why. This is a navigation aid, not a score or stop signal.
5. **Offer useful moves.** Make 2-3 concrete options when there is a real choice: continue, return to the objective, or capture/park a branch. Recommend a move when the evidence warrants it, without demanding permission to keep exploring.

## Delivery

Default to a compact conversational snapshot, not a template-heavy report:

- **Anchor:** What were we actually trying to accomplish?
- **Route and discovery:** Where did we go, and what did we learn or produce?
- **Bearing:** How does the current thread relate to the anchor?
- **Next move:** What is worth doing now, and what should we preserve for later?

Keep the normal version roughly 100-180 words or shorter if the answer is obvious. For an explicit quick check, use 3-5 sentences. Expand into a project-level review only when requested or a consequential decision depends on it.

## Initiation and boundaries

- Initiate occasionally when the next step would commit substantial time, money, code, authority or reputation to a tangential direction; when several topic shifts make the anchor hard to see; or when progress is technically strong but the original intent has been displaced.
- Do **not** run on a timer, after a fixed number of messages, during routine execution, or as a compulsory approval checkpoint. Do not repeat a recent periscope unless the bearing has materially changed.
- Treat an intentional pivot as legitimate. Keep unfinished or minority ideas visible without pretending they serve the original objective.
- If work is underway, make the next move compatible with current commitments and describe costs of switching when material.
- Reuse current sources before searching for new ones. Do not mistake confident synthesis for verified progress. The user remains the authority over direction and canonical context.

For contrasting examples of useful and unhelpful interruptions, read [examples](references/examples.md) only when designing, testing or refining this skill.

## Optional durable checkpoint

For an explicitly requested archival or factory handoff, save the operator-reviewed fields as JSON and use `python3 scripts/render_checkpoint.py <input.json>` to render a consistent Markdown note. The helper **formats supplied facts only**; it must never infer a goal, select a course or store a note without authorisation. Ordinary conversational periscopes need no script or file.
