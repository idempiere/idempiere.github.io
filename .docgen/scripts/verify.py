#!/usr/bin/env python3
"""Verify generated pages against the code. Exit 1 on errors.

Checks per page in the manifest:
  1. every inline-code symbol exists in the codemap or verbatim in the page's source files
  2. gen:start / gen:end markers are balanced and named
  3. no em dashes and no banned words inside generated blocks (mirror of the Vale rules)

Usage: python3 -I verify.py <idempiere_clone> <codemap.ranked.json> <manifest.yaml>
"""
import json, re, sys
from pathlib import Path
import yaml

SRC, CM, MAN = (Path(a).resolve() for a in sys.argv[1:4])
DOCS = MAN.parent.parent
cm = json.loads(CM.read_text())
man = yaml.safe_load(MAN.read_text())

known = set()
for t in cm["types"]:
    known |= {t["name"], t["fqn"], t["package"], t["bundle"]}
    for sig in t.get("public_api", []):
        m = re.search(r"(\w+)\s*\(", sig)
        if m: known.add(m.group(1))
for table, e in cm["entities"].items():
    known.add(table); known |= set(e.get("columns", []))
known |= set(cm["bundles"])

BANNED = re.compile(r"\b(seamlessly|streamline[sd]?|leverage|robust|utilize|empowers?|cutting-edge|game-changer|delve|best-in-class|revolutionize)\b", re.I)
CODE = re.compile(r"`([^`]+)`")
IDENT = re.compile(r"^[A-Za-z_@][\w.@]*$")

errors, checked = [], 0
for page in man["pages"]:
    p = DOCS / page["path"]
    text = p.read_text()
    src_text = ""
    for g in page.get("source", []):
        for f in SRC.glob(g):
            src_text += f.read_text(errors="ignore")
    # 1. symbols
    for tok in sorted(set(CODE.findall(text))):
        tok = tok.strip()
        if not IDENT.match(tok) or len(tok) <= 2:     # codes like CO, phrases, SQL fragments
            continue
        checked += 1
        parts = [x for x in re.split(r"[.]", tok) if x]
        ok = tok in known or tok in src_text or all(x in known or x in src_text for x in parts)
        if not ok:
            errors.append(f"{page['path']}: unknown symbol `{tok}`")
    # 2. markers
    starts = re.findall(r"<!-- gen:start id=(\w+) -->", text)
    ends = re.findall(r"<!-- gen:end id=(\w+) -->", text)
    if starts != ends:
        errors.append(f"{page['path']}: unbalanced gen markers {starts} vs {ends}")
    # 3. style inside generated blocks
    for block in re.findall(r"gen:start id=\w+ -->(.*?)<!-- gen:end", text, re.S):
        if "—" in block:
            errors.append(f"{page['path']}: em dash in generated block")
        for w in set(m.group(0).lower() for m in BANNED.finditer(block)):
            errors.append(f"{page['path']}: banned word '{w}' in generated block")

print(f"Pages: {len(man['pages'])} · symbols checked: {checked} · errors: {len(errors)}")
for e in errors:
    print("  ERROR", e)
sys.exit(1 if errors else 0)
