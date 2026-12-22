#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check the links of Open Heavy Machinery's pages against what they point to.

A page of the organisation links files of its repositories, often on `main`
(`blob/main/...#a-heading`). When a repository moves a file or a heading, the
link breaks and nothing says so (F-173: three anchors of the profile pointed
for five days at a README section that had moved). This script resolves every
link that stays inside the organisation:

- a relative link: the file, and its anchor, in the repository being checked;
- github.com/Open-Heavy-Machinery/<repo>/blob/<ref>/<path>[#anchor]: the file at
  that ref (a branch, a tag or a full SHA), and its anchor;
- .../tree/<ref>/<path>: the directory at that ref; .../releases/tag/<tag>:
  the tag (not the release page); .../commit/<sha>: the commit; the bare
  repository: that it exists;
- open-heavy-machinery.github.io/...: the page in the repository GitHub Pages
  serves it from (the website; /open-wiki/, Jekyll; /open-rig/), and its anchor.

An anchor of a Markdown file is a heading's GitHub slug, or an id or name
attribute; of an HTML file, an id or name attribute; of any other file, a line
(#L12, #L12-L20). Other repositories are read from a blobless bare clone, so
no API and no token are needed. Links that leave the organisation (and its
pull requests, issues and Actions runs) are counted, not checked.

Usage: check_links.py [--self REPO=PATH] FILE...
  --self   the repository being checked and its working tree: its own links
           (relative, and to its `main`) are read from the tree, so a pull
           request is checked as it is
  FILE     .html and .md files to read
Environment: OHM_LINKS_REPO_URL, the clone URL with {repo} (default
https://github.com/Open-Heavy-Machinery/{repo}.git), for tests.
Exit 0 every link resolves, 1 one does not, 2 usage or a repository that
cannot be cloned.
"""
import html
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse

ORG = "Open-Heavy-Machinery"
PAGES = "https://open-heavy-machinery.github.io/"
WEBSITE = "open-heavy-machinery.github.io"
# The GitHub Pages sites under PAGES, besides the website itself, and how each is built.
PAGES_SITES = {"open-wiki": "jekyll", "open-rig": "static"}
DEFAULT_BRANCH = "main"

MD_LINK = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
MD_REF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)")
HTML_REF = re.compile(r"""(?:href|src)\s*=\s*(["'])(.*?)\1""", re.S)
HTML_ID = re.compile(r"""\b(?:id|name)\s*=\s*(["'])(.*?)\1""")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^\s*(```|~~~)")
LINE_ANCHOR = re.compile(r"^L\d+(-L\d+)?$")
SKIP_SCHEMES = ("mailto:", "data:", "javascript:", "tel:")


def slug(text):
    """GitHub's heading anchor: lower case, punctuation dropped, spaces to '-'."""
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text)
    text = unicodedata.normalize("NFC", html.unescape(text)).lower()
    return "".join(ch if ch.isalnum() or ch in "-_" else "-" if ch == " " else "" for ch in text)


def md_lines(text, keep_code=False):
    """Lines outside fenced code blocks, with inline code removed (links in code are
    not links), or kept (a heading's anchor keeps its code's text, as on GitHub)."""
    in_fence = False
    for line in text.splitlines():
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            yield line if keep_code else re.sub(r"`[^`]*`", "", line)


def anchors_of(name, text):
    """The anchors a file offers, by its kind; None if any line anchor is accepted."""
    found = {m.group(2) for m in HTML_ID.finditer(text)}
    if name.endswith((".md", ".markdown")):
        seen = {}
        for line in md_lines(text, keep_code=True):
            m = HEADING.match(line)
            if m:
                s = slug(m.group(2))
                k = seen.get(s, 0)
                seen[s] = k + 1
                found.add(s if k == 0 else f"{s}-{k}")
        return found
    if name.endswith((".html", ".htm", ".svg")):
        return found
    return None


def links_in(path):
    """(line, target) for every link of an HTML or Markdown page."""
    text = path.read_text(encoding="utf-8")
    out = []
    if path.suffix == ".md":
        lines = list(md_lines(text))
        for n, line in enumerate(lines, 1):
            for m in MD_LINK.finditer(line):
                out.append((n, m.group(1)))
            m = MD_REF.match(line)
            if m:
                out.append((n, m.group(1)))
            for m in HTML_REF.finditer(line):
                out.append((n, html.unescape(m.group(2))))
    else:
        for m in HTML_REF.finditer(text):
            out.append((text.count("\n", 0, m.start()) + 1, html.unescape(m.group(2))))
    return out


class Tree:
    """A repository's files: a working tree (the one being checked) or a bare clone."""

    def __init__(self, name, path=None, workdir=None):
        self.name = name
        self.path = path
        self.workdir = workdir
        self.bare = None
        self.cache = {}

    def _clone(self):
        if self.bare is None:
            url = os.environ.get("OHM_LINKS_REPO_URL", f"https://github.com/{ORG}/{{repo}}.git").format(repo=self.name)
            dest = pathlib.Path(self.workdir) / f"{self.name}.git"
            r = subprocess.run(["git", "clone", "--quiet", "--bare", "--filter=blob:none", url, str(dest)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"cannot clone {self.name}: {r.stderr.strip()}")
            self.bare = dest
        return self.bare

    def _git(self, *args):
        return subprocess.run(["git", "--git-dir", str(self._clone()), *args], capture_output=True, text=True)

    def _local(self, ref):
        return self.path is not None and ref in (None, DEFAULT_BRANCH)

    def kind(self, ref, rel):
        """'blob', 'tree' or None for a path ('' is the root) at a ref (None: the default branch)."""
        key = ("kind", ref, rel)
        if key not in self.cache:
            if self._local(ref):
                p = self.path / rel
                self.cache[key] = "tree" if p.is_dir() else "blob" if p.is_file() else None
            else:
                r = self._git("cat-file", "-t", f"{ref or DEFAULT_BRANCH}:{rel}")
                self.cache[key] = r.stdout.strip() if r.returncode == 0 else None
        return self.cache[key]

    def read(self, ref, rel):
        key = ("read", ref, rel)
        if key not in self.cache:
            if self._local(ref):
                self.cache[key] = (self.path / rel).read_text(encoding="utf-8", errors="replace")
            else:
                self.cache[key] = self._git("show", f"{ref or DEFAULT_BRANCH}:{rel}").stdout
        return self.cache[key]

    def has_tag(self, tag):
        return self._git("rev-parse", "--verify", "--quiet", f"refs/tags/{tag}^{{}}").returncode == 0

    def has_commit(self, sha):
        return self._git("cat-file", "-e", f"{sha}^{{commit}}").returncode == 0

    def exists(self):
        self._clone()
        return True


class Checker:
    def __init__(self, self_name, self_path, workdir):
        self.self_name = self_name
        self.self_path = self_path
        self.workdir = workdir
        self.trees = {}
        self.checked = 0
        self.external = 0

    def tree(self, name):
        if name not in self.trees:
            local = self.self_path if name == self.self_name else None
            self.trees[name] = Tree(name, local, self.workdir)
        return self.trees[name]

    def anchor(self, tree, ref, rel, frag):
        if not frag:
            return None
        frag = urllib.parse.unquote(frag)
        found = anchors_of(rel, tree.read(ref, rel))
        if found is None:
            return None if LINE_ANCHOR.match(frag) else f"'#{frag}' is not a line of {rel}"
        return None if frag in found else f"no anchor '#{frag}' in {tree.name}/{rel}" + (f" at {ref}" if ref else "")

    def file(self, tree, ref, rel, frag, want="blob"):
        kind = tree.kind(ref, rel)
        where = f"{tree.name}/{rel}" + (f" at {ref}" if ref else "")
        if kind is None:
            return f"no {where}"
        if want == "tree" and kind != "tree":
            return f"{where} is a file, not a directory"
        if want == "blob" and kind != "blob":
            return f"{where} is a directory"
        if kind == "tree":
            return self.readme(tree, ref, rel, frag)
        return self.anchor(tree, ref, rel, frag)

    def readme(self, tree, ref, rel, frag):
        """An anchor on a directory's page is one of the README GitHub shows there."""
        if not frag:
            return None
        base = rel.rstrip("/") + "/" if rel else ""
        dirs = [".github/", "", "docs/"] if not base else [""]
        for d in dirs:
            for name in ("README.md", "readme.md", "README.markdown", "README"):
                cand = base + d + name
                if tree.kind(ref, cand) == "blob":
                    return self.anchor(tree, ref, cand, frag)
        return f"'#{frag}' on {tree.name}/{rel}, which has no README"

    def page(self, tree, site, path, frag):
        """A page of a GitHub Pages site, by its URL path inside the site."""
        path = urllib.parse.unquote(path).lstrip("/")
        if site == "jekyll":
            if path in ("", ) or path.endswith("/"):
                cands = [path + "README.md", path + "index.md", path + "index.html"]
            elif path.endswith(".html"):
                cands = [path[:-5] + ".md", path]
            elif "." in path.rsplit("/", 1)[-1]:
                cands = [path]
            else:
                cands = [path + ".md", path + "/README.md", path + "/index.md", path + ".html"]
        else:
            if path == "" or path.endswith("/"):
                cands = [path + "index.html"]
            elif "." in path.rsplit("/", 1)[-1]:
                cands = [path]
            else:
                cands = [path + "/index.html", path + ".html"]
        for rel in cands:
            if tree.kind(None, rel) == "blob":
                return self.anchor(tree, None, rel, frag)
        return f"no page {PAGES}{'' if tree.name == WEBSITE else tree.name + '/'}{path} in {tree.name}"

    def github(self, url, frag):
        rest = url[len(f"https://github.com/{ORG}"):].strip("/")
        if not rest:
            return None
        parts = rest.split("/")
        repo = parts[0][:-4] if parts[0].endswith(".git") else parts[0]
        tree = self.tree(repo)
        kind = parts[1] if len(parts) > 1 else ""
        if kind in ("blob", "tree", "raw") and len(parts) >= 3:
            ref, rel = parts[2], urllib.parse.unquote("/".join(parts[3:]))
            if not rel:
                return self.readme(tree, ref, "", frag) if tree.kind(ref, "") == "tree" else f"no ref '{ref}' in {repo}"
            return self.file(tree, ref, rel, frag, "tree" if kind == "tree" else "blob")
        if kind == "releases" and len(parts) >= 4 and parts[2] == "tag":
            return None if tree.has_tag(parts[3]) else f"no tag {parts[3]} in {repo}"
        if kind == "commit" and len(parts) >= 3:
            return None if tree.has_commit(parts[2]) else f"no commit {parts[2]} in {repo}"
        if kind == "":
            tree.exists()
            return self.readme(tree, None, "", frag)
        self.external += 1  # pull requests, issues, Actions runs, releases lists: not checked
        self.checked -= 1
        return None

    def check(self, page, target):
        """None if the link resolves, else why not."""
        if not target or target.startswith(SKIP_SCHEMES) or target.startswith("{{"):
            return None
        url, _, frag = target.partition("#")
        url = url.split("?", 1)[0]
        if url.startswith("http://"):
            url = "https://" + url[7:]
        if url.startswith(f"https://github.com/{ORG}"):
            self.checked += 1
            return self.github(url, frag)
        if url.startswith(PAGES.rstrip("/")):
            self.checked += 1
            path = url[len(PAGES.rstrip("/")):].lstrip("/")
            first = path.split("/", 1)[0]
            if first in PAGES_SITES:
                return self.page(self.tree(first), PAGES_SITES[first], path[len(first):], frag)
            return self.page(self.tree(WEBSITE), "static", path, frag)
        if re.match(r"^[a-z][a-z0-9+.-]*:|^//", url):
            self.external += 1
            return None
        # relative to the page, inside the repository being checked
        self.checked += 1
        root = self.self_path
        rel_page = page.resolve().relative_to(root)
        if not url:
            return self.anchor(self.tree(self.self_name), None, str(rel_page), frag)
        dest = (page.parent / urllib.parse.unquote(url)).resolve()
        try:
            rel = dest.relative_to(root)
        except ValueError:
            return f"leaves the repository: {target}"
        site = PAGES_SITES.get(self.self_name, "static" if self.self_name == WEBSITE else None)
        if site and (dest.is_dir() or not dest.suffix):
            return self.page(self.tree(self.self_name), site, str(rel) + ("/" if url.endswith("/") or dest.is_dir() else ""), frag)
        return self.file(self.tree(self.self_name), None, str(rel), frag, "tree" if dest.is_dir() else "blob")


def main(argv):
    args = list(argv)
    self_name, self_path = None, pathlib.Path.cwd().resolve()
    if args[:1] == ["--self"] and len(args) > 1:
        name, _, path = args[1].partition("=")
        self_name, self_path = name, pathlib.Path(path or ".").resolve()
        args = args[2:]
    if self_name is None:
        self_name = self_path.name
    if not args or any(a.startswith("-") for a in args):
        print(__doc__.split("Usage:")[1].strip(), file=sys.stderr)
        return 2
    missing = [a for a in args if not pathlib.Path(a).is_file()]
    if missing:
        print(f"check_links: no such file: {', '.join(missing)}", file=sys.stderr)
        return 2
    problems = []
    with tempfile.TemporaryDirectory(prefix="check_links-") as workdir:
        c = Checker(self_name, self_path, workdir)
        try:
            for f in args:
                page = pathlib.Path(f)
                for line, target in links_in(page):
                    why = c.check(page, target)
                    if why:
                        problems.append(f"{f}:{line}: {target}: {why}")
        except RuntimeError as e:
            print(f"check_links: {e}", file=sys.stderr)
            return 2
    for p in problems:
        print(p)
    print(f"check_links: {len(args)} page(s), {c.checked} link(s) checked, {c.external} outside the organisation "
          f"or not checkable (not checked), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
