#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The OHM 1.0 manifest's page and its JSON name the same versions.

    tools/check_manifest.py releases/ohm-1.0.md releases/ohm-1.0.json

Every component of the JSON has one row in the page's "The versions" table,
with the same version; a component marked "planned" in the JSON is marked
*(planned...)* in its row, and one that is not, is not. Each commit is 40 hex
digits. Exit 0 when they agree, 1 otherwise. Standard library only.
"""
import json
import re
import sys


def rows(md):
    table = md.split("## The versions", 1)[1].split("\n## ", 1)[0]
    out = {}
    for line in table.splitlines():
        m = re.match(r"\| \[([a-z-]+)\]\([^)]*\) \| (.+?) \|", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def main(argv):
    if len(argv) != 2:
        print(__doc__.split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    md = open(argv[0], encoding="utf-8").read()
    manifest = json.load(open(argv[1], encoding="utf-8"))
    table = rows(md)
    bad = 0
    names = [c["repo"] for c in manifest["components"]]
    for extra in sorted(set(table) - set(names)):
        print(f"FAIL  {extra}: in the page's table, not in the JSON")
        bad += 1
    for c in manifest["components"]:
        cell = table.get(c["repo"])
        if cell is None:
            print(f"FAIL  {c['repo']}: in the JSON, not in the page's table")
            bad += 1
            continue
        ok = c["version"] in cell and re.fullmatch(r"[0-9a-f]{40}", c["commit"])
        planned = "*(planned" in cell
        if not ok or planned != bool(c.get("planned")):
            print(f"FAIL  {c['repo']}: JSON {c['version']} (planned: {bool(c.get('planned'))}), page '{cell}'")
            bad += 1
        else:
            print(f"ok    {c['repo']} {c['version']} {c['commit'][:7]}" + (" (planned)" if planned else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
