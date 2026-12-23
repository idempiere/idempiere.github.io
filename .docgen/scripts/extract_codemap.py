#!/usr/bin/env python3
"""Deterministic codemap extractor for iDempiere (no LLM).

Usage: python3 -I extract_codemap.py <repo_root> <out_dir>

Produces:
  codemap.json   bundles, DS services, extension points, classified types, migrations
  summary.md     human-readable overview of what was found
"""
import json, re, sys, hashlib, collections
from pathlib import Path
import xml.etree.ElementTree as ET
import tree_sitter_java as tsj
from tree_sitter import Language, Parser

ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
JAVA = Language(tsj.language())
parser = Parser(JAVA)
SKIP = ("/lib/", "/target/", "/bin/", "/coverage-report/", "/migration-historic/")

# ---------- 1. OSGi bundles ----------
def parse_manifest(p):
    text = p.read_text(errors="ignore").replace("\r", "")
    text = re.sub(r"\n ", "", text)  # unfold continuation lines
    h = {}
    for line in text.split("\n"):
        if ":" in line:
            k, v = line.split(":", 1)
            h[k.strip()] = v.strip()
    def split_list(v):
        out, depth, cur = [], 0, ""
        for ch in v or "":
            if ch == '"': depth ^= 1
            if ch == "," and not depth:
                out.append(cur); cur = ""
            else: cur += ch
        if cur: out.append(cur)
        return [x.split(";")[0].strip() for x in out if x.strip()]
    return {
        "symbolic_name": h.get("Bundle-SymbolicName", "").split(";")[0],
        "name": h.get("Bundle-Name"),
        "version": h.get("Bundle-Version"),
        "fragment_host": h.get("Fragment-Host", "").split(";")[0] or None,
        "require_bundle": split_list(h.get("Require-Bundle")),
        "import_package": split_list(h.get("Import-Package")),
        "export_package": split_list(h.get("Export-Package")),
    }

bundles = {}
for mf in sorted(ROOT.glob("*/META-INF/MANIFEST.MF")):
    b = parse_manifest(mf)
    b["dir"] = mf.parent.parent.name
    bundles[b["dir"]] = b
for feat in sorted(ROOT.glob("*-feature")):
    bundles.setdefault(feat.name, {"dir": feat.name, "symbolic_name": feat.name, "kind": "feature"})

# ---------- 2. Declarative Services ----------
services = []
for x in sorted(ROOT.glob("*/OSGI-INF/*.xml")):
    try:
        r = ET.parse(x).getroot()
    except ET.ParseError:
        continue
    impl = r.find("implementation")
    provides = [p.get("interface") for p in r.iter("provide")]
    refs = [rf.get("interface") for rf in r.iter("reference")]
    props = {p.get("name"): p.get("value") for p in r.iter("property") if p.get("name")}
    services.append({
        "bundle": x.parent.parent.name, "file": str(x.relative_to(ROOT)),
        "name": r.get("name"), "implementation": impl.get("class") if impl is not None else None,
        "provides": provides, "references": refs, "properties": props,
    })

# ---------- 3. Eclipse extension points (plugin.xml) ----------
extensions = []
for px in sorted(ROOT.glob("*/plugin.xml")):
    try:
        r = ET.parse(px).getroot()
    except ET.ParseError:
        continue
    for ext in r.iter("extension"):
        classes = sorted({e.get("class") for e in ext.iter() if e.get("class")})
        extensions.append({"bundle": px.parent.name, "point": ext.get("point"),
                           "id": ext.get("id"), "classes": classes})
    for ep in r.iter("extension-point"):
        extensions.append({"bundle": px.parent.name, "declares_point": ep.get("id"),
                           "name": ep.get("name")})

# ---------- 4. Java types ----------
def text(n, src): return src[n.start_byte:n.end_byte].decode("utf8", "ignore")

ROLE_RULES = [  # (role, predicate on type dict)
    ("generated-interface", lambda t: t["name"].startswith("I_") and t["kind"] == "interface"),
    ("generated-model",     lambda t: t["name"].startswith("X_")),
    ("test",                lambda t: "/src/test/" in t["file"] or t["bundle"].endswith(".test")),
    ("model",               lambda t: (t["extends"] or "").startswith("X_") or (t["extends"] or "").startswith("M")
                                       and t["package"].endswith(".model") and t["name"].startswith("M")),
    ("process",             lambda t: t["extends"] in ("SvrProcess",) or "Process" in t["annotations"]),
    ("callout",             lambda t: t["extends"] == "CalloutEngine" or "IColumnCallout" in t["implements"]
                                       or "Callout" in t["annotations"]),
    ("model-validator",     lambda t: "ModelValidator" in t["implements"]),
    ("event-handler",       lambda t: t["extends"] in ("AbstractEventHandler", "ModelEventHandler")
                                       or "EventHandler" in t["implements"]),
    ("accounting-doc",      lambda t: t["extends"] == "Doc" or re.match(r"Doc_\w+", t["name"] or "")),
    ("server-processor",    lambda t: t["extends"] == "AdempiereServer"),
    ("ui-form",             lambda t: "IFormController" in t["implements"] or t["extends"] in ("ADForm", "CustomForm")),
    ("ui-editor",           lambda t: t["extends"] == "WEditor"),
    ("factory",             lambda t: any(re.match(r"I\w*Factory$", i) for i in t["implements"])),
    ("i18n-bundle",         lambda t: t["extends"] == "ListResourceBundle"),
    ("pack-in-out-handler", lambda t: t["extends"] == "AbstractElementHandler"),
    ("vendored-lib",        lambda t: t["bundle"] == "org.apache.ecs"),
    ("ui-component",        lambda t: t["extends"] in ("Window", "Panel", "Div", "InfoPanel", "Borderlayout", "Vlayout", "Hlayout")),
    ("exception",           lambda t: (t["extends"] or "").endswith("Exception")),
    ("servlet",             lambda t: t["extends"] == "HttpServlet"),
    ("service-interface",   lambda t: t["kind"] == "interface" and t["name"].startswith("I")),
]

def classify(t):
    for role, pred in ROLE_RULES:
        try:
            if pred(t): return role
        except Exception:
            pass
    return "other"

TABLE_NAME = re.compile(r'Table_Name\s*=\s*"([^"]+)"')
TABLE_ID = re.compile(r'Table_ID\s*=\s*(\d+)')

def bundle_of(path):
    return path.relative_to(ROOT).parts[0]

types = []
for jf in sorted(ROOT.rglob("*.java")):
    sp = "/" + str(jf.relative_to(ROOT))
    if any(s in sp for s in SKIP):
        continue
    src = jf.read_bytes()
    tree = parser.parse(src)
    pkg = ""
    for c in tree.root_node.children:
        if c.type == "package_declaration":
            pkg = text(c, src).replace("package", "").replace(";", "").strip()
    for node in tree.root_node.children:
        if node.type not in ("class_declaration", "interface_declaration", "enum_declaration", "record_declaration", "annotation_type_declaration"):
            continue
        name = node.child_by_field_name("name")
        ext = node.child_by_field_name("superclass")
        impls = node.child_by_field_name("interfaces")
        mods = next((c for c in node.children if c.type == "modifiers"), None)
        anns = [re.sub(r"^@|\(.*$", "", text(a, src), flags=re.S) for a in (mods.children if mods else []) if "annotation" in a.type]
        impl_names = re.findall(r"\b([A-Z]\w*)\b(?:<[^>]*>)?", text(impls, src).replace("implements", "")) if impls else []
        if node.type == "interface_declaration":
            ex = next((c for c in node.children if c.type == "extends_interfaces"), None)
            impl_names = re.findall(r"\b([A-Z]\w*)", text(ex, src).replace("extends", "")) if ex else []
        body = node.child_by_field_name("body")
        pub_methods = []
        if body:
            for m in body.children:
                if m.type in ("method_declaration", "constructor_declaration"):
                    mm = next((c for c in m.children if c.type == "modifiers"), None)
                    mt = text(mm, src) if mm else ""
                    if "public" in mt or "protected" in mt or node.type == "interface_declaration":
                        sig = text(m, src).split("{")[0].split(";")[0]
                        sig = re.sub(r"@\w+(\([^)]*\))?\s*", "", sig)
                        pub_methods.append(" ".join(sig.split()))
        prev = node.prev_sibling
        has_doc = bool(prev and prev.type == "block_comment" and text(prev, src).startswith("/**"))
        doc = ""
        if has_doc:
            d = re.sub(r"^/\*\*|\*/$", "", text(prev, src).strip())
            d = re.sub(r"^\s*\*\s?", "", d, flags=re.M)
            d = re.split(r"\n\s*@", d)[0]
            d = re.sub(r"<[^>]+>|\{@\w+\s+([^}]*)\}", r"\1", d)
            d = " ".join(d.split())
            doc = re.split(r"(?<=[.!?])\s", d)[0][:200]
        s = src.decode("utf8", "ignore")
        t = {
            "name": text(name, src) if name else None,
            "fqn": f"{pkg}.{text(name, src)}" if name else None,
            "package": pkg, "kind": node.type.replace("_declaration", ""),
            "bundle": bundle_of(jf), "file": str(jf.relative_to(ROOT)),
            "extends": re.sub(r"<.*", "", text(ext, src).replace("extends", "").strip()) if ext else None,
            "implements": impl_names, "annotations": anns,
            "public_api_count": len(pub_methods), "public_api": pub_methods[:60],
            "has_javadoc": has_doc, "doc": doc, "loc": s.count("\n"),
            "struct_hash": hashlib.sha1("\n".join(pub_methods).encode()).hexdigest()[:12],
        }
        if t["name"] and t["name"].startswith("I_") and t["kind"] == "interface":
            t["columns"] = sorted(set(re.findall(r'COLUMNNAME_(\w+)\s*=', s)))
        m1, m2 = TABLE_NAME.search(s), TABLE_ID.search(s)
        if m1: t["table_name"] = m1.group(1)
        if m2: t["table_id"] = int(m2.group(1))
        t["role"] = classify(t)
        if "DocAction" in t["implements"]: t["is_document"] = True
        types.append(t)

# ---------- 5. Migrations (Application Dictionary changes) ----------
AD_INSERT = re.compile(r"INSERT\s+INTO\s+(AD_\w+)", re.I)
migrations = {}
for rel in sorted((ROOT / "migration").iterdir()):
    if not rel.is_dir(): continue
    pg = list(rel.rglob("postgresql/*.sql"))
    tables = collections.Counter()
    for f in pg:
        for m in AD_INSERT.finditer(f.read_text(errors="ignore")):
            tables[m.group(1)] += 1
    migrations[rel.name] = {"postgresql_scripts": len(pg), "ad_inserts": dict(tables.most_common(12))}

# ---------- 6. Derived: domain entities, bundle stats ----------
by_table = collections.defaultdict(dict)
for t in types:
    if t["role"] == "generated-interface":
        e = by_table[t.get("table_name") or t["name"][2:]]
        e.update(interface=t["fqn"], table_id=t.get("table_id"), columns=t.get("columns", []), bundle=t["bundle"])
for t in types:
    if t["role"] == "generated-model":
        by_table[t["name"][2:]]["generated"] = t["fqn"]
for t in types:
    if t["role"] == "model" and t["extends"] and t["extends"].startswith("X_"):
        by_table[t["extends"][2:]]["model"] = t["fqn"]

codemap = {
    "repo": "idempiere/idempiere", "bundles": bundles, "ds_services": services,
    "extensions": extensions, "types": types, "entities": by_table, "migrations": migrations,
}
(OUT / "codemap.json").write_text(json.dumps(codemap, indent=1))

# ---------- 7. Summary ----------
roles = collections.Counter(t["role"] for t in types)
per_bundle = collections.defaultdict(collections.Counter)
for t in types: per_bundle[t["bundle"]][t["role"]] += 1
provided = collections.Counter(p for s in services for p in s["provides"])
points = collections.Counter(e["point"] for e in extensions if e.get("point"))
non_gen = [t for t in types if t["role"] not in ("generated-model", "generated-interface", "test")]
doc_cov = sum(t["has_javadoc"] for t in non_gen) / max(1, len(non_gen))

L = ["# iDempiere codemap summary\n",
     f"- Bundles (incl. features): {len(bundles)}",
     f"- Java types: {len(types)} (non-generated, non-test: {len(non_gen)})",
     f"- Type-level Javadoc coverage (non-generated): {doc_cov:.0%}",
     f"- Document entities (implement DocAction): {sum(1 for t in types if t.get('is_document'))}",
     f"- DS service components: {len(services)}",
     f"- plugin.xml extensions: {sum(1 for e in extensions if e.get('point'))}",
     f"- Entities (tables with generated model): {sum(1 for v in by_table.values() if 'generated' in v)}, with hand-written M-class: {sum(1 for v in by_table.values() if 'generated' in v and 'model' in v)}",
     "\n## Types by role\n", "| Role | Count |", "|---|---|"]
L += [f"| {r} | {c} |" for r, c in roles.most_common()]
L += ["\n## Bundles (Java code only)\n", "| Bundle | Types | Top roles |", "|---|---|---|"]
for b, c in sorted(per_bundle.items(), key=lambda kv: -sum(kv[1].values())):
    L.append(f"| {b} | {sum(c.values())} | " + ", ".join(f"{r} {n}" for r, n in c.most_common(4)) + " |")
L += ["\n## Most provided OSGi service interfaces\n", "| Interface | Implementations |", "|---|---|"]
L += [f"| `{i}` | {n} |" for i, n in provided.most_common(15)]
L += ["\n## Extension points used (plugin.xml)\n", "| Point | Uses |", "|---|---|"]
L += [f"| `{p}` | {n} |" for p, n in points.most_common(15)]
L += ["\n## Migrations per release (PostgreSQL)\n", "| Release | Scripts | Top AD tables inserted |", "|---|---|---|"]
for r, m in migrations.items():
    L.append(f"| {r} | {m['postgresql_scripts']} | " + ", ".join(f"{k} {v}" for k, v in list(m["ad_inserts"].items())[:5]) + " |")
(OUT / "summary.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:9]))
