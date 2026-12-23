#!/usr/bin/env python3
"""Rank codemap types, apply depth rules, and build LLM-ready views.

Usage: python3 -I build_views.py <repo_root> <codemap.json> <depth.yaml> <out_dir>

Writes:
  codemap.ranked.json         types enriched with fan_in, rank, percentile, level, detail
  views/global.md             orientation view for every expert
  views/module/<bundle>.md    one view per bundle
  views/entity/<table>.md     one view per table that has a hand-written model class
  views/sizes.md              token estimate per view vs budget
"""
import json, re, sys, collections
from pathlib import Path
import yaml

ROOT, CM, CFG, OUT = (Path(a).resolve() for a in sys.argv[1:5])
cm = json.loads(CM.read_text())
cfg = yaml.safe_load(CFG.read_text())
types = cm["types"]
by_fqn = {t["fqn"]: t for t in types if t["fqn"]}
by_simple = collections.defaultdict(list)
for t in types:
    if t["name"]:
        by_simple[t["name"]].append(t["fqn"])
pkg_types = collections.defaultdict(set)
for t in types:
    pkg_types[t["package"]].add(t["name"])

# ---------- 1. Dependency edges (type -> type it references) ----------
IMPORT = re.compile(r"^import\s+(static\s+)?([\w.]+)(\.\*)?\s*;", re.M)
TOKEN = re.compile(r"\b([A-Z][A-Za-z0-9_]*)\b")
edges = collections.defaultdict(set)
files = collections.defaultdict(list)
for t in types:
    files[t["file"]].append(t)
for f, ts in files.items():
    src = (ROOT / f).read_text(errors="ignore")
    explicit, wild = {}, [ts[0]["package"]]
    for m in IMPORT.finditer(src):
        if m.group(1):
            continue
        if m.group(3):
            wild.append(m.group(2))
        else:
            explicit[m.group(2).rsplit(".", 1)[-1]] = m.group(2)
    body = re.sub(r"/\*.*?\*/|//[^\n]*|\"(?:\\.|[^\"\\])*\"", " ", src, flags=re.S)
    refs = set()
    for tok in set(TOKEN.findall(body)):
        if tok in explicit and explicit[tok] in by_fqn:
            refs.add(explicit[tok]); continue
        for p in wild:
            if tok in pkg_types.get(p, ()):
                refs.add(f"{p}.{tok}"); break
    for t in ts:
        edges[t["fqn"]] |= {r for r in refs if r != t["fqn"] and r in by_fqn}

# ---------- 2. Fan-in + PageRank ----------
fan_in = collections.Counter()
for s, ds in edges.items():
    for d in ds:
        fan_in[d] += 1
nodes = list(by_fqn)
N, damping = len(nodes), 0.85
pr = dict.fromkeys(nodes, 1 / N)
for _ in range(40):
    nxt = dict.fromkeys(nodes, (1 - damping) / N)
    dangling = sum(pr[n] for n in nodes if not edges.get(n))
    for s in nodes:
        out = edges.get(s)
        if out:
            share = damping * pr[s] / len(out)
            for d in out:
                nxt[d] += share
    for n in nodes:
        nxt[n] += damping * dangling / N
    pr = nxt
ranked = sorted(nodes, key=lambda n: -pr[n])
pos = {n: i for i, n in enumerate(ranked)}

exported = {(b["dir"], p) for b in cm["bundles"].values() for p in b.get("export_package", []) or []}

# ---------- 3. Depth rules ----------
def matches(rule, t):
    m = rule.get("match", {})
    if "role" in m and t["role"] not in m["role"]: return False
    if "is_document" in m and bool(t.get("is_document")) != m["is_document"]: return False
    if "exported" in m and t["exported"] != m["exported"]: return False
    if "rank_top" in m and t["rank_pos"] >= m["rank_top"]: return False
    return True

for t in types:
    f = t["fqn"]
    t["fan_in"] = fan_in.get(f, 0)
    t["rank"] = pr.get(f, 0)
    t["rank_pos"] = pos.get(f, N)
    t["percentile"] = 1 - t["rank_pos"] / N
    t["exported"] = (t["bundle"], t["package"]) in exported
    t["depends_on"] = sorted(edges.get(f, ()))
    rule = next(r for r in cfg["rules"] if matches(r, t))
    t["level"], t["detail"] = rule["level"], rule.get("detail", "standard")

(OUT).mkdir(parents=True, exist_ok=True)
(OUT / "codemap.ranked.json").write_text(json.dumps({**cm, "types": types}, indent=1))

# ---------- 4. Rendering ----------
def short(fqn): return fqn.rsplit(".", 1)[-1]

def render(t, detail):
    head = f"- `{t['name']}` [{t['role']}]"
    if t.get("is_document"): head += " [document]"
    if detail == "skeleton":
        extra = f" table={t['table_name']}" if t.get("table_name") else ""
        return head + extra
    rel = []
    if t["extends"]: rel.append(f"extends {t['extends']}")
    if t["implements"]: rel.append("implements " + ", ".join(t["implements"][:6]))
    line = head + (" — " + "; ".join(rel) if rel else "") + f" (fan-in {t['fan_in']})"
    if t.get("doc"): line += f"\n  {t['doc']}"
    if detail == "rich" and t["level"] == "D4":
        sigs = t["public_api"][:25]
        if sigs:
            line += "\n" + "\n".join(f"    · {s}" for s in sigs)
            if t["public_api_count"] > 25:
                line += f"\n    · … +{t['public_api_count'] - 25} more"
    return line

def tok(s): return len(s) // 4  # rough estimate: ~4 chars per token

sizes = []
V = OUT / "views"
(V / "module").mkdir(parents=True, exist_ok=True)
(V / "entity").mkdir(parents=True, exist_ok=True)

# global view
code_bundles = collections.Counter(t["bundle"] for t in types)
g = ["# iDempiere — global codemap view", "",
     "Runtime: Java 17, OSGi/Equinox, Maven+Tycho, ZK web UI, PostgreSQL/Oracle.",
     "Metadata-driven: windows, tabs, fields, menus, processes and workflows live in the Application Dictionary (DB), not in this map.", "",
     "## Bundles (D1)"]
for d, b in sorted(cm["bundles"].items()):
    if b.get("kind") == "feature" or d not in code_bundles:
        continue
    req = ", ".join(r for r in b.get("require_bundle", []) if r in cm["bundles"]) or "-"
    g.append(f"- **{d}** — {b.get('name') or ''} · {code_bundles[d]} types · requires: {req}")
roles = collections.Counter(t["role"] for t in types)
g += ["", "## Type roles", ", ".join(f"{r} {n}" for r, n in roles.most_common()), "",
      f"## Top {cfg['views']['global']['top_types']} types by PageRank"]
top = [by_fqn[n] for n in ranked if by_fqn[n]["role"] not in ("generated-model", "generated-interface", "test")]
for t in top[: cfg["views"]["global"]["top_types"]]:
    g.append(render(t, "standard").split("\n")[0] + f" · {t['bundle']}")
g += ["", "## Extension surface (OSGi service interfaces with implementations)"]
prov = collections.Counter(p for s in cm["ds_services"] for p in s["provides"])
g += [f"- `{short(i)}` ×{n}" for i, n in prov.most_common(20)]
gtext = "\n".join(g) + "\n"
(V / "global.md").write_text(gtext)
sizes.append(("global", tok(gtext), cfg["views"]["global"]["budget_tokens"]))

# module views
deep_min = cfg["views"]["module"]["deep_score_min"]
for b in sorted(code_bundles):
    ts = sorted((t for t in types if t["bundle"] == b), key=lambda t: (t["package"], -t["rank"]))
    L = [f"# Module view: {b}", ""]
    bi = cm["bundles"].get(b, {})
    if bi.get("export_package"): L.append("Exports: " + ", ".join(bi["export_package"]))
    svc = [s for s in cm["ds_services"] if s["bundle"] == b]
    if svc:
        L += ["", "## OSGi services provided"]
        L += [f"- {short(s['implementation'] or '?')} → {', '.join(short(p) for p in s['provides'])}" for s in svc]
    ext = [e for e in cm["extensions"] if e["bundle"] == b and e.get("point")]
    if ext:
        L += ["", "## Extensions (plugin.xml)"]
        L += [f"- {e['point']}: {', '.join(short(c) for c in e['classes'][:5])}" for e in ext]
    cur, gen_count = None, collections.Counter()
    for t in ts:
        if t["level"] in ("D2",) or t["role"] in ("generated-model", "generated-interface"):
            gen_count[t["role"]] += 1
            continue
        if t["package"] != cur:
            cur = t["package"]; L += ["", f"## {cur}"]
        detail = "rich" if (t["detail"] == "rich" or t["percentile"] >= deep_min) and t["level"] == "D4" else \
                 ("standard" if t["detail"] != "skeleton" else "skeleton")
        L.append(render(t, detail))
    if gen_count:
        L += ["", "## Summarised (not listed)", ", ".join(f"{r} {n}" for r, n in gen_count.items()) +
              " — see entity views for tables/columns."]
    text = "\n".join(L) + "\n"
    budget = cfg["views"]["module"]["budget_tokens"]
    if tok(text) <= budget:
        (V / "module" / f"{b}.md").write_text(text)
        sizes.append((f"module:{b}", tok(text), budget))
        continue
    # Too big: split into an index view + one view per package (D2).
    idx = L[:L.index("") + 1] if "" in L else L[:2]
    idx = [f"# Module view (index): {b}", "", "Split by package because the full view exceeds the budget.", ""]
    by_pkg = collections.defaultdict(list)
    for t in ts:
        if t["level"] != "D2" and t["role"] not in ("generated-model", "generated-interface"):
            by_pkg[t["package"]].append(t)
    (V / "module" / b).mkdir(exist_ok=True)
    for pkg, pts in sorted(by_pkg.items()):
        P = [f"# Package view: {pkg} ({b})", ""]
        P += [render(t, "rich" if (t["detail"] == "rich" or t["percentile"] >= deep_min) and t["level"] == "D4" else "standard") for t in pts]
        ptext = "\n".join(P) + "\n"
        if tok(ptext) > budget:  # still too big: rich only for the top-ranked, standard for the rest
            cut = sorted(pts, key=lambda t: -t["rank"])[:40]
            keep = {t["fqn"] for t in cut}
            P = [f"# Package view: {pkg} ({b})", "", "Signatures shown for the 40 highest-ranked types; others standard."]
            P += [render(t, "rich" if t["fqn"] in keep and t["level"] == "D4" else "standard") for t in pts]
            ptext = "\n".join(P) + "\n"
        (V / "module" / b / f"{pkg}.md").write_text(ptext)
        sizes.append((f"package:{pkg}", tok(ptext), budget))
        top = ", ".join(t["name"] for t in sorted(pts, key=lambda t: -t["rank"])[:6])
        idx.append(f"- **{pkg}** — {len(pts)} types · key: {top}")
    if gen_count:
        idx += ["", "Summarised: " + ", ".join(f"{r} {n}" for r, n in gen_count.items())]
    itext = "\n".join(idx) + "\n"
    (V / "module" / f"{b}.md").write_text(itext)
    sizes.append((f"module:{b} (index)", tok(itext), budget))

# entity views
RELATED_ROLES = {"callout", "process", "model-validator", "event-handler", "accounting-doc", "ui-form", "factory"}
reverse = collections.defaultdict(set)
for s, ds in edges.items():
    for d in ds:
        reverse[d].add(s)
for table, e in sorted(cm["entities"].items()):
    if "model" not in e:
        continue
    m = by_fqn.get(e["model"])
    keys = [k for k in (e.get("model"), e.get("generated"), e.get("interface")) if k]
    related = sorted({r for k in keys for r in reverse.get(k, ()) if by_fqn[r]["role"] in RELATED_ROLES},
                     key=lambda r: (by_fqn[r]["role"], r))
    L = [f"# Entity view: {table}", "",
         f"AD_Table_ID={e.get('table_id')} · interface {short(e.get('interface', '-'))} · generated {short(e.get('generated', '-'))} · model {short(e['model'])}"]
    if m:
        L += ["", "## Model class", render({**m, "level": "D4"}, "rich")]
    L += ["", f"## Columns ({len(e.get('columns', []))})", ", ".join(e.get("columns", []))]
    if related:
        L += ["", "## Related logic (references this entity)"]
        L += [f"- `{short(r)}` [{by_fqn[r]['role']}] · {by_fqn[r]['bundle']}" for r in related[:60]]
    text = "\n".join(L) + "\n"
    (V / "entity" / f"{table}.md").write_text(text)
    sizes.append((f"entity:{table}", tok(text), cfg["views"]["entity"]["budget_tokens"]))

# sizes report
over = [s for s in sizes if s[1] > s[2]]
S = ["# View sizes (≈ tokens, 4 chars/token estimate)", "",
     f"- Views: {len(sizes)} · over budget: {len(over)}", "",
     "| View | ≈ Tokens | Budget | Status |", "|---|---|---|---|"]
show = [s for s in sizes if s[0].startswith(("global", "module:org.adempiere.base", "module:org.adempiere.ui.zk", "package:"))] + sorted(
    (s for s in sizes if s[0].startswith("entity:")), key=lambda s: -s[1])[:10]
for name, n, b in show:
    S.append(f"| {name} | {n:,} | {b:,} | {'OVER' if n > b else 'ok'} |")
ent = [s[1] for s in sizes if s[0].startswith("entity:")]
if ent:
    S += ["", f"Entity views: {len(ent)} · median ≈{sorted(ent)[len(ent)//2]:,} tokens · max ≈{max(ent):,} (top 10 shown above)"]
S += ["", "## Top 25 types by PageRank", "", "| # | Type | Role | Fan-in | Bundle |", "|---|---|---|---|---|"]
for i, n in enumerate(ranked[:25], 1):
    t = by_fqn[n]
    S.append(f"| {i} | `{t['name']}` | {t['role']} | {t['fan_in']} | {t['bundle']} |")
(V / "sizes.md").write_text("\n".join(S) + "\n")
print("\n".join(S))
