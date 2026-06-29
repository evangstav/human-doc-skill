# human-doc

An [Agent Skill](https://agentskills.io) that gives coding agents a consistent, low-noise HTML style for **human-facing documents** — briefs, architecture reviews, gap analyses, comparisons, ADR-style write-ups, pre/post-meeting reads, and stakeholder memos.

Output is a **single self-contained HTML file**: all CSS inlined, no JavaScript, no external assets. It renders identically over `file://`, in email previewers, and pasted into Slack.

## What it enforces

- A refined "wiki" CSS (one canonical stylesheet, no per-doc drift)
- `h1` + subtitle + meta bar + TOC + anchored `h2` + footnotes structure
- Tables over bullet lists for anything with 3+ fields
- **Inline SVG diagrams** with strict connector-routing rules: orthogonal-only paths, no line-through-node, comb-not-fan for one-to-many, and a no-line band for cross-cutting services

## Diagram validator

`scripts/check-svg.py` parses every connector path in a document's SVGs and flags the three things that make diagrams look messy:

```bash
python3 scripts/check-svg.py yourdoc.html
```

- **diagonal** segments (any path segment not sharing an x or y with the previous point)
- segments that pass **through a node** they don't connect to
- **fan** smells (4+ connectors on one node → use a comb)

Exit code is non-zero on any error, so it gates cleanly in CI or a hook.

### Optional auto-validation hook

`scripts/hook-check-svg.sh` is a `PostToolUse` wrapper that runs the validator automatically whenever an agent writes a human-doc HTML file, and blocks with the report on failure. See the "Optional: auto-validation hook" section in `SKILL.md` for the settings snippet. Requires `jq` and `python3`.

## Install

Drop the `human-doc/` directory into your agent's skills folder (e.g. `~/.claude/skills/human-doc/` for Claude Code, or `~/.agents/skills/` as a cross-runtime alias). The skill activates when you ask for a brief, architecture review, gap analysis, comparison doc, or any shareable HTML document.

## Layout

```
human-doc/
├── SKILL.md                      # the skill: rules, structure, diagram conventions
├── assets/
│   ├── template.html             # copy-and-fill starter with the full inlined CSS
│   ├── wiki.css                  # canonical stylesheet (single source of truth)
│   ├── svg-snippet.html          # vertical chain + comb + no-line band example
│   └── svg-more-examples.html    # left-to-right pipeline + layered-tier examples
├── scripts/
│   ├── check-svg.py              # diagram routing validator
│   └── hook-check-svg.sh         # optional PostToolUse hook wrapper
└── references/
    └── checklist.md              # pre-merge checklist
```

## License

MIT — see [LICENSE](LICENSE).
