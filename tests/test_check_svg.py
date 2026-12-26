"""Tests for scripts/check-svg.py and the hook wrapper. Standard library only."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "scripts" / "check-svg.py"
HOOK = ROOT / "scripts" / "hook-check-svg.sh"

NODE = '<rect x="100" y="0" width="100" height="100"/>'
THROUGH = '<path d="M0 50 L300 50"/>'
DIAGONAL = '<path d="M0 0 L10 10"/>'


class TempDirTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.doc = Path(tmp.name) / "doc.html"

    def check(self, *svg_bodies, args=()):
        self.doc.write_text("".join("<svg>%s</svg>" % b for b in svg_bodies),
                            encoding="utf-8")
        return run_checker(self.doc, *args)


def run_checker(path, *args):
    return subprocess.run([sys.executable, str(CHECKER), str(path), *args],
                          capture_output=True, encoding="utf-8")


class CheckerTest(TempDirTest):
    def assertError(self, result, text):
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(text, result.stdout)

    def assertClean(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("0 warning(s)", result.stdout)

    def test_orthogonal_connector_between_nodes_is_clean(self):
        self.assertClean(self.check(NODE + '<path d="M0 50 L100 50"/>'))

    def test_diagonal_is_an_error(self):
        self.assertError(self.check(DIAGONAL), "DIAGONAL")

    def test_line_through_node_is_an_error(self):
        self.assertError(self.check(NODE + THROUGH), "THROUGH")

    def test_containers_may_be_crossed(self):
        for marker in ('class="band"', 'id="vnet-1"', 'data-container="1"'):
            with self.subTest(marker):
                rect = NODE.replace("<rect", "<rect " + marker)
                self.assertClean(self.check(rect + THROUGH))

    def test_arrowheads_in_defs_are_ignored(self):
        self.assertClean(self.check("<defs><marker>%s</marker></defs>" % DIAGONAL))

    def test_fan_is_a_warning_not_an_error(self):
        paths = "".join('<path d="M200 %d L300 %d"/>' % (y, y) for y in (20, 40, 60, 80))
        result = self.check(NODE + paths)
        self.assertEqual(result.returncode, 0)
        self.assertIn("possible fan", result.stdout)

    def test_every_curve_command_is_reported(self):
        for curve in ("C1 1 2 2 20 0", "S2 2 20 0", "Q5 5 20 0", "T20 0",
                      "A5 5 0 0 1 20 0", "a5 5 0 0 1 10 0"):
            with self.subTest(curve):
                result = self.check('<path d="M0 0 L10 0 %s L30 0"/>' % curve)
                self.assertError(result, "curve command")
                self.assertIn("1 error(s)", result.stdout)

    def test_stroke_width_is_not_read_as_width(self):
        rect = NODE.replace("<rect", '<rect stroke-width="2"')
        self.assertError(self.check(rect + THROUGH), "THROUGH")

    def test_svg_option_selects_one_diagram(self):
        self.assertClean(self.check(NODE, DIAGONAL, args=("--svg", "1")))
        self.assertError(self.check(NODE, DIAGONAL, args=("--svg", "2")), "svg#2")

    def test_svg_option_out_of_range_is_not_reported_as_clean(self):
        for index in ("0", "9"):
            with self.subTest(index):
                self.assertEqual(self.check(NODE, args=("--svg", index)).returncode, 2)


class RepositoryFilesTest(unittest.TestCase):
    def test_shipped_diagrams_are_clean(self):
        for name in ("assets/template.html", "assets/svg-snippet.html",
                     "assets/svg-more-examples.html", "examples/validator-brief.html"):
            with self.subTest(name):
                result = run_checker(ROOT / name)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("0 warning(s)", result.stdout)

    def test_broken_example_fails(self):
        result = run_checker(ROOT / "examples/broken-diagram.html")
        self.assertEqual(result.returncode, 1)
        self.assertIn("THROUGH", result.stdout)

    def test_inlined_css_matches_wiki_css(self):
        css = (ROOT / "assets/wiki.css").read_text(encoding="utf-8")
        css = re.sub(r"\A/\*.*?\*/", "", css, flags=re.S).strip()
        for name in ("assets/template.html", "examples/validator-brief.html"):
            with self.subTest(name):
                html = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn(css, html)


@unittest.skipUnless(shutil.which("jq") and shutil.which("bash"), "needs jq and bash")
class HookTest(TempDirTest):
    def hook(self, html):
        self.doc.write_text(html, encoding="utf-8")
        payload = json.dumps({"tool_input": {"file_path": str(self.doc)}})
        result = subprocess.run(["bash", str(HOOK)], input=payload,
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_blocks_a_human_doc_with_a_bad_diagram(self):
        out = json.loads(self.hook('<p class="subtitle">x</p><svg>%s</svg>' % DIAGONAL))
        self.assertEqual(out["decision"], "block")
        self.assertIn("DIAGONAL", out["reason"])

    def test_is_silent_for_clean_or_unrelated_files(self):
        self.assertEqual(self.hook('<p class="subtitle">x</p><svg>%s</svg>' % NODE), "")
        self.assertEqual(self.hook("<svg>%s</svg>" % DIAGONAL), "")


if __name__ == "__main__":
    unittest.main()
