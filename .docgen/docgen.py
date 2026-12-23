#!/usr/bin/env python3
"""docgen: keep docs.idempiere.org in sync with the iDempiere code and Application Dictionary.

Run from the repository root:

  python3 -I .docgen/docgen.py <command> [options]      (or: npm run docgen -- <command>)

Commands
  codemap      Extract the codemap from the iDempiere clone and build ranked views.
  ad           Application Dictionary: check | extract | views (needs IDEMPIERE_DSN for extract).
  reference    Regenerate script-generated pages (no LLM), e.g. column tables.
  stale        List pages whose source code changed structurally since the last accepted run.
               --update records the current state as accepted (commit .docgen/state afterwards).
  prompts      Write one prompt bundle per stale LLM page to <out>/prompts for an LLM step.
  verify       Check every symbol on generated pages against the code, plus markers and style.
  restructure  Move pages by a YAML plan, rewrite links, add redirects (see .docgen/restructure/).
  check        Lint docgen-owned pages (front matter, markdownlint, Vale if installed), then build the site.
  all          codemap, reference, stale, prompts, verify. What CI runs.
"""
import argparse, fnmatch, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent
SCRIPTS = HERE / "scripts"

def load_yaml(p):
    import yaml
    return yaml.safe_load(Path(p).read_text())

def cfg():
    c = load_yaml(HERE / "config.yaml")
    c["idempiere_source"] = os.environ.get("IDEMPIERE_SRC", c["idempiere_source"])
    for k in ("idempiere_source", "out", "state", "manifest", "depth"):
        c[k] = (ROOT / c[k]).resolve()
    return c

def run(*args, **kw):
    print("$", " ".join(str(a) for a in args), flush=True)
    r = subprocess.run([str(a) for a in args], **kw)
    if r.returncode:
        sys.exit(r.returncode)
    return r

def py(script, *args):
    return run(sys.executable, "-I", SCRIPTS / script, *args)

def need_source(c):
    if not (c["idempiere_source"] / "org.adempiere.base").is_dir():
        sys.exit(f"iDempiere clone not found at {c['idempiere_source']}. Set idempiere_source in .docgen/config.yaml or IDEMPIERE_SRC.")

# ---------------------------------------------------------------- commands
def cmd_codemap(c, a):
    need_source(c)
    c["out"].mkdir(parents=True, exist_ok=True)
    py("extract_codemap.py", c["idempiere_source"], c["out"])
    py("build_views.py", c["idempiere_source"], c["out"] / "codemap.json", c["depth"], c["out"])

def cmd_ad(c, a):
    if a.action == "check":
        need_source(c); py("ad_extract.py", "check", "--source", c["idempiere_source"])
    elif a.action == "extract":
        dsn = os.environ.get(c["dictionary"]["dsn_env"])
        if not dsn:
            sys.exit(f"Set {c['dictionary']['dsn_env']} to a libpq connection string for a seeded iDempiere database.")
        langs = ",".join(c["dictionary"].get("languages") or [])
        py("ad_extract.py", "extract", "--dsn", dsn, "--out", c["out"] / "ad", *(["--lang", langs] if langs else []))
    else:
        py("ad_extract.py", "views", "--ad", c["out"] / "ad" / "ad.json", "--codemap", c["out"] / "codemap.ranked.json", "--out", c["out"] / "views")

def cmd_reference(c, a):
    need_source(c)
    man = load_yaml(c["manifest"])
    for page in man["pages"]:
        if page.get("generator") != "script" or (a.page and page["id"] not in a.page):
            continue
        s = page["script"]
        if s["name"] == "entity_reference":
            py("gen_entity_reference.py", c["idempiere_source"], ROOT / page["path"], *s["tables"])
        else:
            sys.exit(f"{page['id']}: unknown script {s['name']}")

def _fingerprints(c):
    """Structural fingerprint per manifest page: changes only when signatures, types, columns change."""
    cm_path = c["out"] / "codemap.ranked.json"
    if not cm_path.exists():
        sys.exit("No codemap yet. Run: docgen codemap")
    cm = json.loads(cm_path.read_text())
    per_file = {}
    for t in cm["types"]:
        key = json.dumps([t.get("fqn"), t.get("extends"), sorted(t.get("implements", [])), sorted(t.get("annotations", [])),
                          t.get("struct_hash"), t.get("columns", [])], sort_keys=True)
        per_file.setdefault(t["file"], []).append(key)
    files = {f: hashlib.sha1("\n".join(sorted(v)).encode()).hexdigest()[:16] for f, v in per_file.items()}
    pages = {}
    for page in load_yaml(c["manifest"])["pages"]:
        matched = sorted(f for f in files if any(fnmatch.fnmatch(f, g) for g in page.get("source", [])))
        pages[page["id"]] = {"generator": page.get("generator"), "files": {f: files[f] for f in matched},
                             "hash": hashlib.sha1("".join(files[f] for f in matched).encode()).hexdigest()[:16]}
    return pages

def cmd_stale(c, a):
    now = _fingerprints(c)
    state_file = c["state"] / "fingerprints.json"
    before = json.loads(state_file.read_text()) if state_file.exists() else {}
    stale = []
    for pid, fp in now.items():
        old = before.get(pid)
        if not old or old["hash"] != fp["hash"]:
            changed = sorted(f for f in fp["files"] if (old or {}).get("files", {}).get(f) != fp["files"][f])
            changed += sorted(f for f in (old or {}).get("files", {}) if f not in fp["files"])
            stale.append({"id": pid, "generator": fp["generator"], "changed_files": changed, "new": old is None})
        if not fp["files"]:
            print(f"WARNING {pid}: no source file matched its globs")
    c["out"].mkdir(parents=True, exist_ok=True)
    (c["out"] / "stale.json").write_text(json.dumps(stale, indent=1))
    print(f"stale pages: {len(stale)} of {len(now)}")
    for s in stale:
        print(f"  {s['id']:<28} {s['generator']:<7} {'new' if s['new'] else ', '.join(s['changed_files'][:3])}")
    if a.update:
        c["state"].mkdir(parents=True, exist_ok=True)
        state_file.write_text(json.dumps(now, indent=1, sort_keys=True) + "\n")
        print(f"accepted state written to {state_file.relative_to(ROOT)}")

def cmd_prompts(c, a):
    stale_file = c["out"] / "stale.json"
    stale = json.loads(stale_file.read_text()) if stale_file.exists() else []
    man = {p["id"]: p for p in load_yaml(c["manifest"])["pages"]}
    outdir = c["out"] / "prompts"
    if outdir.exists():
        shutil.rmtree(outdir)
    outdir.mkdir(parents=True)
    common = (HERE / "experts" / "_common.md").read_text()
    n = 0
    for s in stale:
        page = man[s["id"]]
        if page.get("generator") != "llm":
            continue
        expert = (HERE / "experts" / f"{page['expert']}.md").read_text()
        views = []
        for v in page.get("views", []):
            kind, _, name = v.partition(":")
            views.append({"global": "views/global.md", "entity": f"views/entity/{name}.md",
                          "module": f"views/module/{name}.md", "package": f"views/module/*/{name}.md"}[kind if name else "global"])
        body = [f"# Update page `{page['path']}`", "",
                "You are a documentation expert for docs.idempiere.org. Update the page so its generated blocks match the code.", "",
                "## Task", "",
                f"- Page: `{page['path']}` (template `{page.get('template')}`, level {page.get('level')}, personas {', '.join(page.get('personas', []))})",
                f"- {'Create the page' if s['new'] else 'Changed source files: ' + ', '.join(f'`{f}`' for f in s['changed_files'])}",
                f"- Read these source files in the iDempiere clone (`{c['idempiere_source']}`): " + ", ".join(f"`{g}`" for g in page.get("source", [])),
                f"- Codemap views (under `{c['out']}`): " + ", ".join(f"`{v}`" for v in views),
                "- Intent notes: " + (", ".join(f"`{i}`" for i in page.get("intent", [])) or "none"),
                "- Change only text between the gen markers, and only what the code change requires.",
                "- Afterwards run `python3 -I .docgen/docgen.py verify` and fix every error it reports.", "",
                "## Rules for every expert", "", common, "", "## Expert instructions", "", expert]
        (outdir / f"{s['id']}.md").write_text("\n".join(body) + "\n")
        n += 1
    print(f"prompt bundles: {n} in {outdir.relative_to(ROOT) if outdir.is_relative_to(ROOT) else outdir}")

def cmd_verify(c, a):
    need_source(c)
    py("verify.py", c["idempiere_source"], c["out"] / "codemap.ranked.json", c["manifest"])

def cmd_restructure(c, a):
    py("restructure.py", "--plan", a.plan, *(["--dry-run"] if a.dry_run else []))

def cmd_check(c, a):
    """Lint the pages docgen owns (manifest pages and area index pages), then build the site.
    Other pages are checked by the repository's lint workflow on each pull request."""
    man = load_yaml(c["manifest"])
    pages = [p["path"] for p in man["pages"]] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").glob("*/index.md"))
    pages += sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs" / "start-here").glob("*.md"))
    run("npm", "run", "-s", "lint:frontmatter")
    run("npx", "--yes", "markdownlint-cli2@0.23.2", *pages)
    if shutil.which("vale"):
        run("vale", "--minAlertLevel=error", *pages)
    else:
        print("vale not installed, skipping (pip install vale)")
    if not a.no_build:
        run("npm", "run", "build")

def cmd_all(c, a):
    cmd_codemap(c, a)
    a.page = None
    cmd_reference(c, a)
    a.update = False
    cmd_stale(c, a)
    cmd_prompts(c, a)
    cmd_verify(c, a)

def main():
    ap = argparse.ArgumentParser(prog="docgen", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("codemap")
    p = sub.add_parser("ad"); p.add_argument("action", choices=["check", "extract", "views"])
    p = sub.add_parser("reference"); p.add_argument("--page", nargs="*")
    p = sub.add_parser("stale"); p.add_argument("--update", action="store_true")
    sub.add_parser("prompts")
    sub.add_parser("verify")
    p = sub.add_parser("restructure"); p.add_argument("--plan", required=True); p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("check"); p.add_argument("--no-build", action="store_true")
    sub.add_parser("all")
    a = ap.parse_args()
    globals()[f"cmd_{a.cmd}"](cfg(), a)

if __name__ == "__main__":
    main()
