#!/usr/bin/env bash
# PostToolUse(Write|Edit) hook for the human-doc skill.
#
# Reads the hook JSON on stdin. If the file just written is a human-doc HTML
# document that contains an inline SVG, it runs check-svg.py against it. On
# failure it emits a PostToolUse "block" decision so the diagram routing errors
# (diagonals / curves / line-through-node) are fed back to the model and fixed.
# Fan warnings alone do not block.
#
# Self-locating: finds check-svg.py next to this script, so it works wherever
# the skill is installed. Register it from settings.json with the absolute path
# to this file (see the skill's "Optional: auto-validation hook" section).

here="$(cd "$(dirname "$0")" && pwd)"
payload="$(cat)"

f="$(printf '%s' "$payload" | jq -r '.tool_input.file_path // .tool_response.filePath // empty' 2>/dev/null)"
[ -n "$f" ] || exit 0
case "$f" in
  *.html|*.htm) ;;
  *) exit 0 ;;
esac
[ -f "$f" ] || exit 0

# Scope to human-doc documents with a diagram: require the subtitle dek AND an
# inline SVG. A random HTML file with an icon won't have class="subtitle", so we
# don't false-block arbitrary SVGs (which legitimately contain diagonals).
grep -q '<svg' "$f" 2>/dev/null || exit 0
grep -q 'class="subtitle"' "$f" 2>/dev/null || exit 0

out="$(python3 "$here/check-svg.py" "$f" 2>&1)"
rc=$?
[ "$rc" -eq 0 ] && exit 0

jq -n --arg o "$out" '{decision:"block", reason:("human-doc SVG validation failed for the file just written. Fix these diagram routing issues (orthogonal connectors only, no line-through-node, comb instead of fan), then re-write the file:\n\n" + $o)}'
exit 0
