#!/usr/bin/env python3
"""Move docs into the Diátaxis + persona structure, rewrite links, write redirects.

Run from the repo root on a clean branch:  python3 -I .docgen/docgen.py restructure --plan <plan.yaml> [--dry-run]
Idempotent per move: entries whose source no longer exists are skipped.
"""
import json, os, re, subprocess, sys
from pathlib import Path, PurePosixPath

DOCS = Path("docs")

import argparse, yaml
ap = argparse.ArgumentParser(description="Move docs pages by a YAML plan, rewrite links, write redirects.")
ap.add_argument("--plan", required=True, help="YAML plan, see .docgen/restructure/")
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()
DRY = args.dry_run
plan = yaml.safe_load(open(args.plan))
MOVES = [(m["from"], m["to"]) for m in plan.get("moves", [])]
REPLACED = {r["page"]: r["redirect_to"] for r in plan.get("replaced", [])}
FOLDER_URLS = {r["from"]: r["to"] for r in plan.get("folder_redirects", [])}
LABELS = plan.get("labels", {})
REMOVE_EMPTY = plan.get("remove_empty_folders", [])
REDIRECT_COMMENT = plan.get("description", args.plan)
CATEGORY_DESCRIPTIONS = plan.get("category_descriptions", {})

def url_of(rel):
    """Docusaurus URL for a doc file path relative to docs/."""
    p = PurePosixPath(rel)
    stem = p.with_suffix("")
    if p.stem in ("index", "README") or p.stem == p.parent.name:
        stem = p.parent
    return "/docs/" + str(stem).strip(".").strip("/") if str(stem) not in (".", "") else "/docs"

def is_doc(p): return p.suffix in (".md", ".mdx")

# ---------- build file map
file_map = {}   # old rel -> new rel
for old, new in MOVES:
    src = DOCS / old
    if not src.exists():
        continue
    if src.is_dir():
        for f in src.rglob("*"):
            if f.is_file():
                r = f.relative_to(DOCS).as_posix()
                file_map[r] = new + r[len(old):]
    else:
        file_map[old] = new
all_files = [f.relative_to(DOCS).as_posix() for f in DOCS.rglob("*") if f.is_file()]
def new_of(rel): return file_map.get(rel, rel)

url_map = {}
for old, new in file_map.items():
    if is_doc(Path(old)):
        url_map[url_of(old)] = url_of(new)
for old, target in REPLACED.items():
    url_map[url_of(old)] = target
url_map.update(FOLDER_URLS)
# category slugs of moved folders
def had_page(folder):
    cj = DOCS / folder / "_category_.json"
    if cj.exists() and (json.loads(cj.read_text()).get("link") or {}).get("type") == "generated-index":
        return True
    return any((DOCS / folder / n).exists() for n in ("index.md", "index.mdx", "README.md"))
for old, new in MOVES:
    if (DOCS / old).is_dir() and had_page(old):
        url_map["/docs/" + old] = "/docs/" + new

def map_url(u):
    base, _, frag = u.partition("#")
    base = base.rstrip("/") or base
    for cand in (base, re.sub(r"\.mdx?$", "", base)):
        if cand in url_map:
            return url_map[cand] + ("#" + frag if frag else "")
    # prefix match for folders
    for o in sorted(url_map, key=len, reverse=True):
        if base.startswith(o + "/"):
            return url_map[o] + base[len(o):] + ("#" + frag if frag else "")
    return None

# ---------- rewrite links in every doc (using OLD locations for resolution)
LINK = re.compile(r"(\]\(|<img [^>]*src=\"|import [^'\"]* from ['\"]|require\(['\"])([^)\"'\s]+)")
changes = 0
new_texts = {}
for rel in all_files:
    if not is_doc(Path(rel)):
        continue
    text = (DOCS / rel).read_text()
    old_dir = PurePosixPath(rel).parent
    new_dir = PurePosixPath(new_of(rel)).parent
    def fix(m):
        global changes
        pre, target = m.group(1), m.group(2)
        if re.match(r"^(https?:|mailto:|#|@site/|@theme|@docusaurus|data:)", target):
            return m.group(0)
        if target.startswith("/docs"):
            nu = map_url(target)
            if nu and nu != target:
                changes += 1; return pre + nu
            return m.group(0)
        if target.startswith("/"):
            return m.group(0)
        path, _, frag = target.partition("#")
        resolved = os.path.normpath(str(old_dir / path)).replace("\\", "/")
        if resolved in REPLACED:
            changes += 1; return pre + REPLACED[resolved] + ("#" + frag if frag else "")
        if resolved in file_map or (resolved in all_files and new_of(rel) != rel):
            nt = os.path.relpath(new_of(resolved), str(new_dir)).replace("\\", "/")
            if not nt.startswith("."): nt = "./" + nt
            nt += ("#" + frag if frag else "")
            if nt != target:
                changes += 1; return pre + nt
            return m.group(0)
        if not Path(path).suffix and resolved not in all_files:   # extension-less doc URL
            old_url = url_of(rel)
            abs_old = os.path.normpath(str(PurePosixPath(old_url).parent / path)) if not rel.endswith(("index.md", "index.mdx")) else os.path.normpath(old_url + "/" + path)
            nu = map_url(abs_old)
            if nu:
                changes += 1; return pre + nu + ("#" + frag if frag else "")
            if new_of(rel) != rel:   # page moved but link target did not: make absolute
                changes += 1; return pre + abs_old + ("#" + frag if frag else "")
        return m.group(0)
    nt = LINK.sub(fix, text)
    if nt != text:
        new_texts[rel] = nt

print(f"files to move: {len(file_map)} · doc URLs remapped: {len(url_map)} · links rewritten: {changes} in {len(new_texts)} files")
if DRY:
    for o, n in list(url_map.items())[:15]: print(f"  {o} -> {n}")
    sys.exit(0)

for rel, nt in new_texts.items():
    (DOCS / rel).write_text(nt)
for old, new in MOVES:
    src, dst = DOCS / old, DOCS / new
    if not src.exists():
        continue
    dst.parent.mkdir(parents=True, exist_ok=True)
    tracked = subprocess.run(["git", "ls-files", "--error-unmatch", str(src)], capture_output=True).returncode == 0 or \
        bool(subprocess.run(["git", "ls-files", str(src)], capture_output=True, text=True).stdout.strip())
    if tracked:
        subprocess.run(["git", "mv", str(src), str(dst)], check=True)
    else:
        import shutil; shutil.move(str(src), str(dst))
for old in REPLACED:
    if (DOCS / old).exists():
        subprocess.run(["git", "rm", "-q", "-f", str(DOCS / old)], check=True)
# remove now-empty old folders (only _category_.json left)
for d in REMOVE_EMPTY:
    cj = DOCS / d / "_category_.json"
    rest = [f for f in (DOCS / d).rglob("*") if f.is_file() and f != cj] if (DOCS / d).exists() else []
    if cj.exists() and not rest:
        subprocess.run(["git", "rm", "-q", str(cj)], check=True)
    elif rest:
        print(f"WARNING: {d} still has files: {[str(r) for r in rest][:5]}")

# category slugs and labels for moved folders
for cj in DOCS.rglob("_category_.json"):
    rel = cj.parent.relative_to(DOCS).as_posix()
    data = json.loads(cj.read_text())
    link = data.get("link") or {}
    changed = False
    if link.get("type") == "generated-index" and link.get("slug") != "/" + rel and any(rel == n or rel.startswith(n + "/") for _, n in MOVES):
        link["slug"] = "/" + rel; data["link"] = link; changed = True
    if rel in LABELS and data.get("label") != LABELS[rel]:
        data["label"] = LABELS[rel]; changed = True
    if rel in CATEGORY_DESCRIPTIONS and isinstance(data.get("link"), dict) and data["link"].get("description") != CATEGORY_DESCRIPTIONS[rel]:
        data["link"]["description"] = CATEGORY_DESCRIPTIONS[rel]; changed = True
    if changed:
        cj.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

# redirects: retarget existing entries, append new ones
rj = Path("redirects.js"); text = rj.read_text()
def retarget(m):
    nu = map_url(m.group(2))
    return m.group(1) + (nu or m.group(2)) + m.group(3)
text = re.sub(r"(to: ')([^']+)(')", retarget, text)
existing = set(re.findall(r"from: '([^']+)'", text))
entries = [f"  {{from: '{o}', to: '{n}'}}," for o, n in sorted(url_map.items()) if o != n and o not in existing]
block = f"\n  // {REDIRECT_COMMENT}\n" + "\n".join(entries) + "\n"
if entries:
    text = text.rstrip().rstrip("];").rstrip() + "\n" + block + "];\n"
rj.write_text(text)
json.dump(url_map, open(".docgen/url-map.json", "w"), indent=1)
print(f"redirects added: {len(entries)}")
