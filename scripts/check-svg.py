#!/usr/bin/env python3
"""
check-svg.py — validate inline-SVG diagrams against the human-doc routing rules.

Catches the things humans miss by eye:
  1. DIAGONAL connectors      — every drawn path segment must share an x or a y
                                with the previous point (axis-aligned). Curves
                                (C/S/Q/T/A) in a connector path are flagged too.
  2. LINE-THROUGH-NODE         — a segment must not pass through the interior of a
                                node rect it does not terminate at.
  3. FAN (one-to-many sprawl)  — 4+ connectors touching a single node is a smell;
                                use a comb (1 feeder + bus + stubs) or a no-line band.

Usage:
    python3 check-svg.py mydoc.html                # scan every <svg> in the file
    python3 check-svg.py mydoc.html --svg 2        # only the 2nd <svg> (1-based)

Conventions the checker relies on (keep your SVG to them):
  - Connectors are <path d="M .. L .. L ..">, absolute M/L/H/V/Z only.
  - Nodes are <rect> elements. CONTAINER rects (boundaries you may route inside)
    are EXCLUDED from the line-through-node check when their class or id contains
    one of: band, container, boundary, vnet, zone, region, cluster, group, lane.
    You can also add data-container="1" to any rect to exclude it.
  - Paths inside <defs>/<marker> (e.g. arrowheads) are ignored automatically.

Exit code: 0 = clean, 1 = one or more ERRORs (warnings alone still exit 0),
2 = no file given or --svg out of range.
"""
import re
import sys

CURVE_ARGS = {"C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}   # numbers per curve command
TOL = 0.6            # px slack for "shares an x/y" and "endpoint on rect edge"
INTERIOR = 2.0       # shrink rects by this much before the crossing test
CONTAINER_WORDS = ("band", "container", "boundary", "vnet", "zone",
                   "region", "cluster", "group", "lane")


def attr(tag, name):
    # The lookbehind stops "width" from matching inside "stroke-width".
    m = re.search(r'(?<![\w-])%s\s*=\s*"([^"]*)"' % re.escape(name), tag)
    return m.group(1) if m else ""


def strip_defs(svg):
    """Remove <defs>...</defs> so arrowhead/marker paths aren't treated as connectors."""
    return re.sub(r"<defs\b.*?</defs>", "", svg, flags=re.S | re.I)


def parse_rects(svg):
    """Return (nodes, containers): lists of (x, y, w, h, label_tag)."""
    nodes, containers = [], []
    for tag in re.findall(r"<rect\b[^>]*>", svg, flags=re.I):
        try:
            x = float(attr(tag, "x")); y = float(attr(tag, "y"))
            w = float(attr(tag, "width")); h = float(attr(tag, "height"))
        except ValueError:
            continue
        ident = (attr(tag, "class") + " " + attr(tag, "id")).lower()
        is_container = (attr(tag, "data-container") not in ("", "0", "false")
                        or any(word in ident for word in CONTAINER_WORDS))
        (containers if is_container else nodes).append((x, y, w, h))
    return nodes, containers


def parse_paths(svg):
    """Return list of (raw_d, points, has_curve) for each connector <path>."""
    out = []
    for tag in re.findall(r"<path\b[^>]*>", svg, flags=re.I):
        d = attr(tag, "d")
        if not d:
            continue
        out.append((d,) + parse_d(d))
    return out


def parse_d(d):
    """Parse a path into a point list; curves contribute only their end point.
    Returns (points, has_curve)."""
    has_curve = bool(re.search(r"[csqtaCSQTA]", d))  # any curve command
    toks = re.findall(r"[MLHVZCSQTAmlhvzcsqta]|-?\d*\.?\d+(?:e-?\d+)?", d)
    pts, cx, cy, start, cmd = [], 0.0, 0.0, None, None
    j = 0
    while j < len(toks):
        t = toks[j]
        if t in "MLHVZCSQTAmlhvzcsqta":
            cmd = t
            j += 1
            if cmd in "Zz" and start is not None:
                cx, cy = start
                pts.append((cx, cy))
            continue
        if cmd is None:                            # numbers before any command
            j += 1
            continue
        # numeric: consume args based on current command
        rel = cmd.islower()
        c = cmd.upper()
        if c in ("M", "L"):
            x = float(toks[j]); y = float(toks[j + 1]); j += 2
            if rel:
                x += cx; y += cy
            cx, cy = x, y
        elif c == "H":
            x = float(toks[j]); j += 1
            if rel:
                x += cx
            cx = x
        elif c == "V":
            y = float(toks[j]); j += 1
            if rel:
                y += cy
            cy = y
        elif c in CURVE_ARGS:
            n = CURVE_ARGS[c]
            args = toks[j:j + n]; j += n
            if len(args) < n:                      # malformed; already an error
                break
            x = float(args[-2]); y = float(args[-1])
            if rel:
                x += cx; y += cy
            cx, cy = x, y
        else:
            j += 1
            continue
        pts.append((cx, cy))
        if c == "M" and start is None:
            start = (cx, cy)
        if c == "M":
            start = (cx, cy)
    return pts, has_curve


def on_rect(px, py, r):
    """True if point is on the boundary or inside rect r (with TOL slack)."""
    x, y, w, h = r
    return (x - TOL <= px <= x + w + TOL) and (y - TOL <= py <= y + h + TOL)


def seg_crosses_interior(p1, p2, r):
    """True if axis-aligned segment p1-p2 passes through the shrunk interior of rect r."""
    x, y, w, h = r
    ix0, iy0, ix1, iy1 = x + INTERIOR, y + INTERIOR, x + w - INTERIOR, y + h - INTERIOR
    if ix1 <= ix0 or iy1 <= iy0:
        return False
    (x1, y1), (x2, y2) = p1, p2
    if abs(x1 - x2) <= TOL:                       # vertical
        if not (ix0 < x1 < ix1):
            return False
        lo, hi = sorted((y1, y2))
        return lo < iy1 and hi > iy0
    if abs(y1 - y2) <= TOL:                       # horizontal
        if not (iy0 < y1 < iy1):
            return False
        lo, hi = sorted((x1, x2))
        return lo < ix1 and hi > ix0
    return False                                   # diagonal handled elsewhere


def check_svg(svg, idx):
    errors, warnings = [], []
    body = strip_defs(svg)
    nodes, _ = parse_rects(body)
    paths = parse_paths(body)
    touch_count = [0] * len(nodes)

    for pi, (d, pts, has_curve) in enumerate(paths, 1):
        label = "svg#%d path#%d" % (idx, pi)
        if has_curve:
            errors.append("%s: curve command (C/S/Q/T/A) in a connector — "
                          "use orthogonal H/V segments only.  d=%r" % (label, d[:60]))
        # segment-by-segment
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) > TOL and abs(a[1] - b[1]) > TOL:
                errors.append("%s: DIAGONAL segment (%.0f,%.0f)->(%.0f,%.0f) — "
                              "drop then across instead." % (label, a[0], a[1], b[0], b[1]))
                continue
            for r in nodes:
                if seg_crosses_interior(a, b, r):
                    # only an error if neither endpoint terminates at this rect
                    if not (on_rect(a[0], a[1], r) or on_rect(b[0], b[1], r)):
                        errors.append("%s: segment (%.0f,%.0f)->(%.0f,%.0f) passes "
                                      "THROUGH node rect (%.0f,%.0f,%.0f,%.0f) it "
                                      "doesn't connect to." %
                                      (label, a[0], a[1], b[0], b[1], *r))
        # fan tally: count node endpoints this path touches
        for end in (pts[0], pts[-1]) if pts else []:
            for ni, r in enumerate(nodes):
                if on_rect(end[0], end[1], r):
                    touch_count[ni] += 1

    for ni, n in enumerate(touch_count):
        if n >= 4:
            warnings.append("svg#%d: node rect (%.0f,%.0f,%.0f,%.0f) has %d connector "
                            "endpoints — possible fan; use a comb or no-line band."
                            % (idx, *nodes[ni], n))
    return errors, warnings


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    path = argv[1]
    only = None
    if "--svg" in argv:
        only = int(argv[argv.index("--svg") + 1])
    with open(path, encoding="utf-8") as f:
        html = f.read()
    svgs = re.findall(r"<svg\b.*?</svg>", html, flags=re.S | re.I)
    if not svgs:
        print("no <svg> found in %s" % path)
        return 0
    if only is not None and not 1 <= only <= len(svgs):
        print("--svg %d is out of range: %s has %d <svg> element(s)" % (only, path, len(svgs)))
        return 2
    all_err, all_warn = [], []
    for i, svg in enumerate(svgs, 1):
        if only and i != only:
            continue
        e, w = check_svg(svg, i)
        all_err += e
        all_warn += w
    for w in all_warn:
        print("WARN  " + w)
    for e in all_err:
        print("ERROR " + e)
    n = len(svgs) if not only else 1
    if all_err:
        print("\n%d error(s), %d warning(s) across %d svg(s)." %
              (len(all_err), len(all_warn), n))
        return 1
    print("OK — %d svg(s) clean (%d warning(s))." % (n, len(all_warn)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
