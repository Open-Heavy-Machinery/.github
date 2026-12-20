#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Tests of check_links.py, with no network: the other repositories are local
git repositories reached through OHM_LINKS_REPO_URL. Run: python3 tools/test_check_links.py"""
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE / "check_links.py"
GH = "https://github.com/Open-Heavy-Machinery"
PAGES = "https://open-heavy-machinery.github.io"


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "init.defaultBranch=main", *args],
                   cwd=cwd, check=True, capture_output=True)


def repo(root, name, files, tag=None):
    d = root / name
    d.mkdir()
    git(d, "init", "-q")
    for rel, text in files.items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    git(d, "add", "-A")
    git(d, "commit", "-q", "-m", "files")
    if tag:
        git(d, "tag", tag)
    return d


class CheckLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = pathlib.Path(cls.tmp.name)
        repo(root, "open-crank", {
            "README.md": "# open-crank\n\n## Run the demo on a real board\n\n## Run the demo on a real board\n\n```\n## not a heading\n```\n",
            "docs/guide.md": "# The guide\n\n## Level 2: your firmware as the engine ECU\n\n<a id=\"pins\"></a>\n\n### 4.6 Runtime (`sim/runtime`)\n",
            "src/a.c": "int a;\n",
        }, tag="v1.0.0")
        repo(root, "open-wiki", {"README.md": "# Wiki\n", "demos/README.md": "# Demos\n\n## 4. The controller on a real board\n"})
        repo(root, "open-heavy-machinery.github.io", {"index.html": '<h2 id="projects">P</h2>', "open-crank/index.html": '<section id="level2"></section>'})
        cls.env = dict(os.environ, OHM_LINKS_REPO_URL=f"file://{root}/{{repo}}")
        cls.self = root / "self"
        cls.self.mkdir()
        (cls.self / "profile").mkdir()
        (cls.self / "profile" / "logo.svg").write_text("<svg/>")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_on(self, text):
        page = self.self / "profile" / "README.md"
        page.write_text(text, encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), "--self", f".github={self.self}", str(page)],
                           capture_output=True, text=True, env=self.env)
        return r.returncode, [l for l in r.stdout.splitlines() if not l.startswith("check_links:")]

    def assertResolves(self, link):
        rc, out = self.run_on(f"[x]({link})\n")
        self.assertEqual((rc, out), (0, []), link)

    def assertBroken(self, link, why):
        rc, out = self.run_on(f"[x]({link})\n")
        self.assertEqual(rc, 1, link)
        self.assertEqual(len(out), 1, out)
        self.assertIn(why, out[0])

    def test_files_on_main_and_at_tags(self):
        self.assertResolves(f"{GH}/open-crank/blob/main/docs/guide.md")
        self.assertResolves(f"{GH}/open-crank/blob/v1.0.0/docs/guide.md")
        self.assertResolves(f"{GH}/open-crank/tree/main/docs")
        self.assertBroken(f"{GH}/open-crank/blob/main/docs/moved.md", "no open-crank/docs/moved.md at main")
        self.assertBroken(f"{GH}/open-crank/tree/main/docs/guide.md", "is a file, not a directory")
        self.assertBroken(f"{GH}/open-crank/blob/v9.9.9/docs/guide.md", "no open-crank/docs/guide.md at v9.9.9")

    def test_anchors_in_markdown(self):
        self.assertResolves(f"{GH}/open-crank/blob/main/docs/guide.md#level-2-your-firmware-as-the-engine-ecu")
        self.assertResolves(f"{GH}/open-crank/blob/main/docs/guide.md#pins")
        self.assertResolves(f"{GH}/open-crank/blob/main/README.md#run-the-demo-on-a-real-board-1")
        self.assertBroken(f"{GH}/open-crank/blob/main/README.md#not-a-heading", "no anchor '#not-a-heading'")
        # a heading with inline code keeps the code's text in its anchor, as on GitHub
        self.assertResolves(f"{GH}/open-crank/blob/main/docs/guide.md#46-runtime-simruntime")
        self.assertBroken(f"{GH}/open-crank/blob/main/docs/guide.md#46-runtime-", "no anchor '#46-runtime-'")

    def test_anchor_on_a_repository_is_its_readme(self):
        # F-173: the profile linked open-crank#<section> after the section had moved
        self.assertResolves(f"{GH}/open-crank#run-the-demo-on-a-real-board")
        self.assertBroken(f"{GH}/open-crank#level-1-governs-level-2-v08", "in open-crank/README.md")

    def test_lines_tags_and_commits(self):
        self.assertResolves(f"{GH}/open-crank/blob/main/src/a.c#L1")
        self.assertBroken(f"{GH}/open-crank/blob/main/src/a.c#main", "is not a line")
        self.assertResolves(f"{GH}/open-crank/releases/tag/v1.0.0")
        self.assertBroken(f"{GH}/open-crank/releases/tag/v1.0.1", "no tag v1.0.1")

    def test_pages(self):
        self.assertResolves(f"{PAGES}/open-crank/#level2")
        self.assertResolves(f"{PAGES}/#projects")
        self.assertResolves(f"{PAGES}/open-wiki/demos/#4-the-controller-on-a-real-board")
        self.assertBroken(f"{PAGES}/open-crank/#level3", "no anchor '#level3'")
        self.assertBroken(f"{PAGES}/open-wiki/demos/#5-x", "no anchor '#5-x' in open-wiki/demos/README.md")
        self.assertBroken(f"{PAGES}/open-tock/", "no page")

    def test_relative_and_outside(self):
        self.assertResolves("logo.svg")
        rc, out = self.run_on("# X\n\n[a](#x) [b](#y) [c](missing.svg) [d](https://example.org/nowhere)\n")
        self.assertEqual(rc, 1)
        self.assertEqual(len(out), 2, out)
        self.assertIn("no anchor '#y'", out[0])
        self.assertIn("no .github/profile/missing.svg", out[1])

    def test_links_in_code_are_not_links(self):
        rc, out = self.run_on("`[a](nothing.md)`\n\n```\n[b](nothing.md)\n```\n")
        self.assertEqual((rc, out), (0, []))


if __name__ == "__main__":
    unittest.main()
