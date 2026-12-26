# human-doc

human-doc is an [Agent Skill](https://agentskills.io) for people who ask coding agents to write HTML documents (briefs, architecture reviews, comparisons) and want them to share one plain layout with readable diagrams.

It contains written instructions for the agent, an HTML template, a stylesheet, and a Python script that checks the connector lines in SVG diagrams. Each document is a single HTML file with its CSS inlined, no JavaScript and no external assets.

## Example

![An example document with a heading, an information bar, a four-step diagram and a table of rules](examples/validator-brief.png)

This is a browser screenshot of [`examples/validator-brief.html`](examples/validator-brief.html), a short document built from the template.

The second file, [`examples/broken-diagram.html`](examples/broken-diagram.html), has a line drawn through a box on purpose. The checker reports it and exits with code 1:

```console
$ python3 scripts/check-svg.py examples/broken-diagram.html
ERROR svg#1 path#1: segment (140,50)->(380,50) passes THROUGH node rect (200,30,120,40) it doesn't connect to.

1 error(s), 0 warning(s) across 1 svg(s).
```

## Install

Clone the repository into your agent's skills folder. The folder must be called `human-doc`, to match the name in `SKILL.md`. For Claude Code:

```bash
git clone https://github.com/evangstav/human-doc-skill.git ~/.claude/skills/human-doc
```

For other agents that support Agent Skills, use the folder they read skills from.

The checker needs Python 3 and nothing else. The optional hook also needs `bash` and `jq`.

## Usage

Ask the agent for a document, for example "write a gap analysis for the team" or "create an architecture review". The description in `SKILL.md` tells the agent when to use the skill.

You can also run the checker yourself, from the repository folder:

```bash
python3 scripts/check-svg.py examples/validator-brief.html                # every diagram in the file
python3 scripts/check-svg.py assets/svg-more-examples.html --svg 2        # only the second diagram
```

### Optional hook

`scripts/hook-check-svg.sh` is a Claude Code `PostToolUse` hook. When the agent writes a document in this style, the hook runs the checker and sends any errors back to the agent. The settings are in the "Optional: auto-validation hook" section of [`SKILL.md`](SKILL.md).

## How it works

`SKILL.md` tells the agent to copy the template, keep the stylesheet unchanged, use tables for structured data, and draw diagrams as inline SVG with horizontal and vertical connectors only.

The checker reads the `<rect>` boxes and `<path>` connectors in each inline SVG and reports:

| Finding | Level |
|---|---|
| A diagonal or curved connector | error |
| A line that passes through a box it does not connect to | error |
| Four or more connector ends on one box | warning |

Errors give exit code 1. Warnings alone give exit code 0. Boxes that act as containers, such as a network boundary, can be crossed if they are marked with `data-container="1"` or a class or id such as `boundary`.

```
SKILL.md                      instructions for the agent
assets/template.html          starting document with the CSS inlined
assets/wiki.css               the stylesheet
assets/svg-snippet.html       diagram: vertical chain, comb, band without lines
assets/svg-more-examples.html diagrams: left-to-right pipeline, layered tiers
references/checklist.md       review checklist for a finished document
scripts/check-svg.py          diagram checker
scripts/hook-check-svg.sh     optional Claude Code hook
examples/                     a finished document and a broken diagram
tests/                        tests for the checker and the hook
```

## Limitations

- Only the connector lines are checked by a script. The other style rules are instructions, and an agent may not follow them.
- The checker reads tags with regular expressions, not an XML parser. It expects double-quoted attributes and explicit `x`, `y`, `width` and `height` on each `<rect>`.
- It ignores `<line>`, `<polyline>`, `<circle>` and `transform`, so a diagram that uses them can pass without being checked.
- It expects one continuous line per `<path>`. A second `M` command in the same path can be reported as a diagonal.
- It does not check whether labels fit in their boxes.
- Some email clients and chat tools do not display HTML and CSS fully. Send the document as a file to open in a browser.

## Tests

The tests use only the Python standard library. The hook tests are skipped if `jq` or `bash` is missing.

```bash
python3 -m unittest discover -s tests -v
```

## Licence

MIT, see [LICENSE](LICENSE).
