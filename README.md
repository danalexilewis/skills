# Skills

A deliberately small, public collection of reusable agent skills. Each addition should make an agent noticeably more useful, without expanding its instructions more than necessary.

**First skill: [Periscope](skills/periscope/SKILL.md)** - briefly return an exploratory conversation or project to its original purpose, preserving the useful detours rather than stopping them.

| Skill | Use |
| --- | --- |
| [Dan's Business Brief](skills/dans-business-brief/SKILL.md) | Write a brief or business case of two pages or less, using Dan Lewis's structure. |
| [R3](skills/r3/SKILL.md) | Review what is there, research what is possible, and recommend a reasonable middle against two extreme options. |
| [Prospecting Setup](skills/prospecting-setup/SKILL.md) | Turn real choices and disagreements into a versioned assessment framework. |
| [Prospecting](skills/prospecting/SKILL.md) | Apply that framework to a lead or cohort, check the evidence and keep separate human judgements. |
| [Storyboard](skills/storyboard/SKILL.md) | Compose an annotated PNG from existing frames. |
| [Storyboard E2E](skills/storyboard-e2e/SKILL.md) | Capture, verify, and render test journeys for a PR. Install alongside Storyboard for the bundled renderer. |

## Install with Vercel's Skills CLI

[Vercel Labs Skills](https://github.com/vercel-labs/skills) discovers `skills/<name>/SKILL.md` in GitHub repositories. The installer needs Node.js 22.20+; it does not need to be installed inside this repository.

```sh
# See what this repository offers
npx skills add danalexilewis/skills --list

# Design a framework, then run it with the local evaluator
npx skills add danalexilewis/skills --skill prospecting-setup prospecting --agent codex --global --yes

# Install the storyboard skills together
npx skills add danalexilewis/skills --skill storyboard storyboard-e2e --agent codex --global --yes

# Install Periscope globally for Codex
npx skills add danalexilewis/skills --skill periscope --agent codex --global --yes

# Install R3 globally for Codex
npx skills add danalexilewis/skills --skill r3 --agent codex --global --yes

# Or for Claude Code (choose any supported agent)
npx skills add danalexilewis/skills --skill periscope --agent claude-code --global --yes

# Install into the current project instead (omit --global)
npx skills add danalexilewis/skills --skill periscope --agent codex --yes
```

See the [official CLI installation reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) for other agents, local/global scope and updates. **Installing via the coding-agent CLI does not automatically install a skill in ChatGPT's own skill library.** For systems that accept a Skill ZIP, package the `skills/periscope` directory and import it through that product's own skill controls.

## Contents

| Location | Purpose |
| --- | --- |
| [`skills/`](skills/periscope/SKILL.md) | Curated, installable skills, each with an entrypoint and optional references or executable helpers. |
| [`AGENTS.md`](AGENTS.md) | Guidance for contributors and agents editing the collection; not an installable skill. |
| [`scripts/check_skills.py`](scripts/check_skills.py) | Offline validation of the published layout and references. |
| [`tests/`](tests/test_periscope.py) | Deterministic tests for script behavior. |

Instructions and skills are different: a skill is activated for a particular kind of work; standing instructions belong in an appropriate agent/project instruction file. We may curate standalone instructions later, but do not copy private workstation or organisation context into this public repository.

## Quality bar

Only publish skills that have a clear trigger, a short purpose, observable useful behavior, minimal agent-specific assumptions, and tests for any bundled scripts. Prefer small practical instructions over encyclopedic prompts. Keep deterministic mechanics in scripts when they genuinely reduce mistakes or repetition; do not add a script merely to make a reflective skill look automated.

```sh
python3 scripts/check_skills.py
python3 -m unittest discover -s tests -v
```

This repository is MIT licensed. The individual skills are public and reusable; installation still grants no service access or execution authority that the target agent did not already have.
