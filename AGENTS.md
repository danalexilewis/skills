# Editing this skills collection

Curate, don't accumulate. Treat each skill as a narrow behavior that earns its place through use.

- Read the existing skill before editing it. Preserve its actual trigger, operator authority and concise output expectations.
- Use `skills/<name>/SKILL.md` with `name` and `description` frontmatter. Put detailed examples in `references/` and repeatable deterministic operations in `scripts/`. Do not add a root-level SKILL.md, which would mask nested discovery.
- Make the skill portable across coding agents and conversations. No private user preferences, non-public project facts, secrets, account identifiers or workstation-specific absolute paths.
- Separate observations from speculation. Do not claim a command or integration was tested when it was not; never grant extra permissions by writing instructions.
- Test all added helper scripts with meaningful positive and rejection cases. Prefer standard-library tools. Avoid dependencies unless a real capability needs them.
- Avoid an ever-growing mandatory process: prefer removing, simplifying or combining overlapping skills. New public skills require deliberate curation, not automatic promotion from a chat correction.
- For all changes, run `python3 scripts/check_skills.py` and `python3 -m unittest discover -s tests -v`. The CLI-discovery CI check also verifies that the published directory layout is recognized by Vercel's Skills tool.
