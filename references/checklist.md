# human-doc — pre-merge checklist

Run through this before reporting a human-facing HTML doc complete.

## Structure
- [ ] Exactly one `<h1>`
- [ ] `<p class="subtitle">` immediately under the H1, one sentence
- [ ] `<div class="meta">` at the top with at minimum: date, status, source
- [ ] `<nav class="toc">` if document has 5+ sections (use an `<ol>`)
- [ ] Every `<h2>` has an `id` and a trailing `<a class="anchor" href="#id">#</a>`
- [ ] `<div class="footnotes">` at the end with generation context and related links

## Self-contained-ness
- [ ] No `<link rel="stylesheet">`
- [ ] No `<script>` tags
- [ ] No `<img src="...">` — diagrams are inline `<svg>`
- [ ] No external fonts (no `@import url("https://...")`)
- [ ] Full CSS inlined in a single `<style>` block in `<head>`
- [ ] CSS matches `assets/wiki.css` (no drift)

## Visual hygiene
- [ ] Tables used for any data with 3+ fields per row (not bullet lists)
- [ ] Pills use the standard classes: `pass`, `fail`, `warn`, `neutral`, `accent`/`slice`
- [ ] No bespoke colours — palette stays within the CSS variables
- [ ] No custom card/grid layouts — use `.twocol .panel` or tables
- [ ] No more than 1–2 inline `style="..."` overrides (otherwise add a CSS class)

## SVG diagrams (run `python3 scripts/check-svg.py yourdoc.html` — it checks the first three)
- [ ] No diagonal connectors — every path segment is axis-aligned (`M x1 y1 L x1 y2 L x2 y2`, drop then across)
- [ ] No connector passes through the interior of a node it doesn't terminate at
- [ ] One-to-many drawn as a comb (1 feeder + bus + stubs), not a fan of diagonals
- [ ] Cross-cutting/platform services in a labelled no-line band, no connectors drawn
- [ ] Nodes aligned on shared centre lines; connectors meet edge midpoints
- [ ] Node labels fit their boxes (SVG text doesn't wrap or clip — widen the rect or shorten the label)
- [ ] SVGs include `role="img"` and `aria-label`

## Content
- [ ] Each section has a leading paragraph explaining what it covers
- [ ] Long bullet lists (6+) converted to tables
- [ ] Code references use `<code>`; full snippets use `<pre>`
- [ ] Status callouts use `<blockquote class="warn">`, not custom boxes
- [ ] Quotes from people/docs use `<blockquote class="quote">`

## Final smoke test
- [ ] Opens cleanly via `file://`
- [ ] No errors in browser console
- [ ] No broken intra-document anchors
- [ ] No "lorem ipsum" or placeholder text left in
