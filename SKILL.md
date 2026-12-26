---
name: human-doc
license: MIT
description: |
  Style for human-facing HTML documentation — briefs, architecture overviews, gap analyses, comparisons, ADR-style write-ups, pre/post-meeting reads, stakeholder memos. Single-file HTML, no JS, no external assets (opens offline via file://, or sent as an attachment). Use when the user asks for "a brief", "a document for the team", "write this up for stakeholders", "create an architecture review", "gap analysis", "comparison doc", "meeting handout", or any HTML doc meant to be shared with humans (not agents). Enforces the refined wiki CSS, h1+subtitle+meta+toc+anchored-h2+footnotes structure, tables over bullets, inline SVG for diagrams.
---

# Human-Facing Documentation Style

A consistent, low-noise, professional HTML format for documents humans actually read: meeting handouts, architecture reviews, gap analyses, comparisons, pre-reads, post-mortems, stakeholder briefs.

## When to use

Trigger this skill whenever the user asks for any of:

- "Write up X" / "create a brief on X" / "document this for the team"
- "Architecture review" / "design doc" / "RFC" / "ADR-style writeup"
- "Gap analysis" / "comparison" / "competitive analysis"
- "Pre-meeting read" / "post-mortem" / "incident report"
- "Stakeholder memo" / "exec brief" / "1-pager" / "2-pager"
- "Make it visual" / "human-readable doc" / "shareable" / "send-as-attachment"
- Anything that should be shared as a single HTML file

## When NOT to use

| Situation | Use instead |
|---|---|
| Agent-facing repo docs (AGENTS.md, CLAUDE.md, README.md) | plain Markdown |
| Slide decks for browser presentation | a slide-deck skill or tool |
| Word / PowerPoint deliverables | `document-skills:docx` or `document-skills:pptx` |
| PDF reports | `document-skills:pdf` |
| Internal tooling / app UIs | regular web stack — not a single-file artifact |

## Hard rules

1. **Single self-contained file.** All CSS inlined in `<style>` block. No `<link rel="stylesheet">`. No external images. No external fonts.
2. **No JavaScript.** Document must work offline and over `file://`, and lose nothing in viewers that strip scripts.
3. **Inline SVG only** for diagrams — never PNG/JPG references.
4. **Always have a `meta` info bar** at the top — date, source, status. Lets the reader orient in 5 seconds.
5. **Tables over bullet lists** for any data with 3+ fields (status, ownership, comparison rows).
6. **Anchored `<h2>` sections** for any document with 5+ sections, plus a `<nav class="toc">` block.
7. **Footnotes block at the end** for sources, related docs, generation context.

## Mandatory structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{Short title}</title>
<style>
/* paste the FULL wiki.css block from assets/wiki.css here */
</style>
</head>
<body>

<h1>{Title}</h1>
<p class="subtitle">{One-line subtitle — what the doc is, who it's for, what to look for}</p>

<div class="meta">
<span><strong>Updated:</strong> YYYY-MM-DD</span>
<span><strong>Author:</strong> ...</span>
<span><strong>Status:</strong> draft | review | locked</span>
<span><strong>Source:</strong> <code>path/or/url</code></span>
</div>

<nav class="toc">
<strong>Contents</strong>
<ol>
  <li><a href="#sec-1">Section 1</a></li>
  <li><a href="#sec-2">Section 2</a></li>
</ol>
</nav>

<h2 id="sec-1">1. Section <a class="anchor" href="#sec-1">#</a></h2>
<p>...</p>

<h2 id="sec-2">2. Section <a class="anchor" href="#sec-2">#</a></h2>
<p>...</p>

<div class="footnotes">
<p>Generated YYYY-MM-DD from {sources}.</p>
<p>Related: <a href="other-doc.html">other doc</a></p>
</div>

</body>
</html>
```

## Quick start

```bash
# Copy the template from this skill's assets/ directory
cp assets/template.html mydoc.html
# Or read it and embed inline as you go
```

The template at `assets/template.html` is the canonical starter — it includes the full inlined CSS, the standard structure, and stubs for each element type. **Always copy from it; do not regenerate the CSS from memory.**

## Available classes — the visual vocabulary

The style stays small on purpose. Reach for these first.

### Headings
- `<h1>` — document title (only one)
- `<h2 id="sec-X">` — section heading, with `<a class="anchor" href="#sec-X">#</a>` after the text
- `<h3>` — subsection inside a section
- `<h4>` — minor heading inside `.twocol` panels, sidebar groups

### Page chrome
- `<p class="subtitle">` — single-sentence dek under the H1
- `<div class="meta">` — info bar at the top (date / status / source). Use `<span>` children separated by `&nbsp;` or natural margins.
- `<nav class="toc">` — table of contents. Use an `<ol>`.
- `<div class="footnotes">` — closing notes, sources, links to related docs.
- `<a class="anchor" href="#sec-X">#</a>` — anchor marker next to H2/H3 (appears on hover).

### Content
- `<table>` — use tables liberally for any data with 2+ fields per row. `<th class="...">` for column headers.
- `<tr class="pass">`, `<tr class="fail">` — whole-row colour tinting for status lists.
- `<code>` and `<pre>` — already styled. `<pre class="arch">` for ASCII art / tree dumps.
- `<blockquote>` — standard accent-left callouts.
- `<blockquote class="warn">` — for caveats, gotchas, things to flag.
- `<blockquote class="quote">` — for actual quotes from people / docs (muted, italic).
- `<svg role="img" aria-label="...">` — diagrams. Use `class="pipeline"` for full-width SVGs with frame + padding.

### Pills (status badges)
Single small pill markup, five variants:
```html
<span class="pill pass">passed</span>
<span class="pill fail">failed</span>
<span class="pill warn">at risk</span>
<span class="pill neutral">n/a</span>
<span class="pill slice">slice 12</span>     <!-- or "accent" — both = brand blue -->
```

### Stat grids (front-page numbers)
```html
<div class="stat-grid">
  <div class="stat"><div class="num">18</div><div class="label">package groups</div></div>
  <div class="stat"><div class="num">99.5%</div><div class="label">availability target</div></div>
</div>
```

### Two-column comparison
```html
<div class="twocol">
  <div class="panel"><h4>Option A</h4>...</div>
  <div class="panel"><h4>Option B</h4>...</div>
</div>
```

### Timeline
```html
<ul class="timeline">
  <li><span class="date">2026-05-12</span> First slice landed. <span class="commit">abc1234</span></li>
  <li><span class="date">2026-05-19</span> Eval threshold met.</li>
</ul>
```

### ASCII architecture block (file trees, ascii diagrams)
```html
<pre class="arch">project/
├── src/
│   └── ...
└── docs/
</pre>
```

## Anti-patterns to refuse

These come up regularly and should be pushed back on:

| Bad | Why | Do instead |
|---|---|---|
| Card grids with shadows + gradients + bespoke colours | Wiki style is intentionally restrained | Tables or `.twocol .panel` boxes |
| Multiple H1s, no H2 anchors | TOC and deep links break | Single H1, H2s with `id` + anchor marker |
| `<style>` block that doesn't match wiki.css | Style drift across docs is the whole problem this skill solves | Copy `assets/wiki.css` verbatim |
| External PNGs / SVG `<img src>` | File becomes non-portable | Inline SVG always |
| External CSS / fonts via `<link>` | Breaks for offline / email readers | Inline everything |
| JavaScript for "interactivity" | Email previewers strip JS; file:// rendering inconsistent | Pure HTML/CSS |
| Bullet lists with 6+ items | Reader skim falls off | Convert to a table |
| Inline `style="..."` on more than 1-2 elements | Style is supposed to be uniform | Add a class to the CSS block once, reuse |
| Very long prose paragraphs | Doc becomes unscannable | Break into short paragraphs + tables; keep paragraphs to 3-4 sentences |

## SVG diagram convention

When you need a diagram, use inline SVG with these guards.

### Style (match the page)
- `<svg role="img" aria-label="What this diagram shows">` — accessibility minimum.
- `class="pipeline"` — wraps the SVG in a framed white card matching the rest of the page.
- Stroke colour: `var(--accent)` is `#1a4d80`. Use that for arrows and primary node strokes.
- Secondary nodes: `#5a5a5a` (--muted). Status: `#1f7a1f` (--pass), `#b32020` (--fail), `#b07b00` (--warn). No custom palettes.
- Always `text-anchor="middle"` for labels in node centres. Define one `<marker>` per arrow colour and reuse it.
- **Size boxes to their labels.** SVG text does not wrap or clip — a label longer than its rect silently overflows. Keep node labels to ~1–2 short words, widen the rect (roughly `7px × characters` at the 12px font), or split into a `<text>` line + smaller `<tspan>`/`.ts` sub-label. Never rely on a label fitting; check the longest one.

### Connector routing — the part that makes diagrams look clean
Messy diagrams are almost always a connector problem: diagonal lines, lines that pass through boxes, and a fan of lines to every node. Follow these rules and the diagram reads cleanly by default.

1. **Orthogonal only.** Every connector is horizontal + vertical segments — never a diagonal. A path is `M x1 y1 L x1 y2 L x2 y2` (drop then across), not `M x1 y1 L x2 y2`. Diagonals are the #1 cause of "messy".
2. **Never route a line through a node.** A segment must not pass over any box it doesn't terminate at. If the straight path would clip a box, route *around*: leave from an edge facing clear space, or step into an empty gutter (the gap between rows/columns) before turning.
3. **One-to-many → "comb", not fan.** When one node connects to a stack of others (e.g. a service to five data stores), draw a single feeder to one shared vertical "bus" line, then short horizontal stubs from the bus into each target. Do **not** draw N separate diagonals from the source — that is what looks chaotic.
4. **Connect at edge midpoints**, consistently: top-down flows enter top-centre and leave bottom-centre; left-right flows enter left-centre, leave right-centre. Align nodes on a shared centre line so connectors are dead straight.
5. **Don't wire cross-cutting services.** Platform/ambient services (identity, registry, monitoring, logging, observability) touch *everything* — drawing those lines guarantees spaghetti. Group them in a labelled band/box with **no connectors** and note the relationship in prose or the caption.
6. **Lay out on a grid.** Pick a column per tier and a row pitch; reuse the same x/y for aligned nodes. Leave gutters (≥40px) between groups so bus lines and turns have room. Containers (VNet/boundary boxes) are fine to draw connectors *inside* — they're not nodes.
7. **Minimise crossings.** Order nodes so related ones are adjacent; if two connectors must cross, cross at a right angle. Fewer, straighter lines beat more, cleverer ones.

### Self-check before shipping a diagram
**Run the validator — don't eyeball it.** The routing rules are geometry, and geometry is exactly what the eye skips. After writing any doc with an SVG diagram:

```bash
python3 scripts/check-svg.py yourdoc.html        # or --svg N for the Nth diagram
```

It parses every connector path and flags: **diagonal** segments (any `L` not sharing an x or y with the previous point, plus curve commands), segments that pass **through a node** they don't terminate at, and **fan** smells (4+ connectors on one node → use a comb or no-line band). Exit code is non-zero on any error, so it gates cleanly. Container rects (class/id containing `band`, `container`, `boundary`, `vnet`, `zone`, `region`, `cluster`, `group`, `lane`, or `data-container="1"`) are excluded from the through-node check — mark your boundary boxes accordingly. Fix every ERROR; treat WARN as "justify or restructure".

Manual backstop if you can't run Python: scan each `<path>` for axis-aligned `L` segments, confirm no segment crosses a box it doesn't connect to, and count lines per node.

Ready-to-adapt clean examples — copy from these rather than hand-rolling routing:
- `assets/svg-snippet.html` — vertical request chain + comb + no-line band.
- `assets/svg-more-examples.html` — left-to-right pipeline, and layered tiers with a comb + no-line band.

All three diagrams in these two files pass `check-svg.py`. Re-run it after you adapt them.

### Optional: auto-validation hook
To validate diagrams automatically on every write instead of relying on the agent to run the script, register `scripts/hook-check-svg.sh` as a `PostToolUse` hook on `Write|Edit`. It reads the hook payload on stdin, and only acts on HTML files that look like human-doc documents (they contain `class="subtitle"` and an inline `<svg>`) — so it never false-blocks an arbitrary SVG icon. On a routing error it returns a `block` decision feeding the report back for a fix; otherwise it's silent. The wrapper self-locates `check-svg.py` beside it, so use the absolute path to wherever you installed the skill:

```json
{
  "hooks": {
    "PostToolUse": [
      { "matcher": "Write|Edit",
        "hooks": [ { "type": "command",
          "command": "/abs/path/to/human-doc/scripts/hook-check-svg.sh",
          "timeout": 20 } ] }
    ]
  }
}
```

Requires `jq` and `python3` on PATH.

## Verification checklist

Before reporting the doc done, confirm:

- [ ] File opens in a browser via `file://` with no errors in console
- [ ] No `<link rel="stylesheet">` and no `<script>` tags
- [ ] No `<img src="...">` — diagrams are inline SVG
- [ ] H1 once, every H2 has `id` and an anchor marker
- [ ] `meta` info bar at top with date and source
- [ ] TOC present if there are 5+ sections
- [ ] Footnotes block at end with generation context
- [ ] Tables used for any data that would otherwise be a long bullet list
- [ ] Pill classes match status semantics (pass / fail / warn / neutral / accent)
- [ ] Every SVG diagram passes `python3 scripts/check-svg.py yourdoc.html` (no diagonals, no line-through-node, no fan)

## Reference files

- `assets/template.html` — copy-and-fill starter with full inlined CSS and standard structure
- `assets/wiki.css` — canonical CSS, single source of truth
- `assets/svg-snippet.html` — example inline SVG diagram (vertical chain + comb + no-line band)
- `assets/svg-more-examples.html` — left-to-right pipeline and layered-tier diagrams
- `scripts/check-svg.py` — validator: flags diagonal / through-node / fan connectors in any doc's SVGs
- `scripts/hook-check-svg.sh` — optional PostToolUse wrapper that runs the validator on human-doc writes
- `references/checklist.md` — pre-merge checklist for review
