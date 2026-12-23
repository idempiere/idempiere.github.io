#!/usr/bin/env python3
"""Application Dictionary extractor for iDempiere (read-only, no LLM).

Pulls the System dictionary (AD_Client_ID=0, active rows) from a seeded database:
windows, tabs, fields, tables, columns, elements, references and list values,
processes and parameters, forms, info windows, menu tree, workflows and nodes,
messages and System Configurator keys, plus translations for chosen languages.

Usage:
  # 1. validate every queried column against the generated I_*.java interfaces (no DB needed)
  python3 -I ad_extract.py check --source ~/src/idempiere

  # 2. extract (needs psycopg 3 or psycopg2; connection from args or PG* env vars)
  python3 -I ad_extract.py extract --dsn "host=localhost dbname=idempiere user=adempiere" \
      --out .docgen/out/ad --lang de_DE,es_CO

  # 3. link to the codemap and write views (window, process, entity enrichment)
  python3 -I ad_extract.py views --ad .docgen/out/ad/ad.json \
      --codemap .docgen/out/codemap.ranked.json --out .docgen/out/views
"""
import argparse, json, re, sys, collections
from pathlib import Path

# table -> columns to read. Every name here is checked by `check` against I_<table>.java.
QUERIES = {
    "AD_Table":        ["AD_Table_ID", "TableName", "Name", "Description", "Help", "AD_Window_ID", "PO_Window_ID", "AccessLevel", "IsView", "EntityType"],
    "AD_Column":       ["AD_Column_ID", "AD_Table_ID", "ColumnName", "AD_Element_ID", "Name", "Description", "Help", "AD_Reference_ID",
                        "AD_Reference_Value_ID", "AD_Val_Rule_ID", "Callout", "DefaultValue", "IsMandatory", "IsKey", "IsParent",
                        "IsUpdateable", "IsIdentifier", "ColumnSQL", "FieldLength", "EntityType"],
    "AD_Element":      ["AD_Element_ID", "ColumnName", "Name", "PrintName", "Description", "Help", "PO_Name", "PO_Description", "PO_Help", "EntityType"],
    "AD_Window":       ["AD_Window_ID", "Name", "Description", "Help", "WindowType", "IsSOTrx", "EntityType"],
    "AD_Tab":          ["AD_Tab_ID", "AD_Window_ID", "AD_Table_ID", "Name", "Description", "Help", "SeqNo", "TabLevel", "IsReadOnly",
                        "IsSingleRow", "DisplayLogic", "WhereClause", "AD_Process_ID", "EntityType"],
    "AD_Field":        ["AD_Field_ID", "AD_Tab_ID", "AD_Column_ID", "Name", "Description", "Help", "SeqNo", "IsDisplayed", "IsDisplayedGrid",
                        "IsReadOnly", "DisplayLogic", "AD_FieldGroup_ID", "IsCentrallyMaintained", "EntityType"],
    "AD_Reference":    ["AD_Reference_ID", "Name", "Description", "Help", "ValidationType", "EntityType"],
    "AD_Ref_List":     ["AD_Ref_List_ID", "AD_Reference_ID", "Value", "Name", "Description", "EntityType"],
    "AD_Process":      ["AD_Process_ID", "Value", "Name", "Description", "Help", "Classname", "ProcedureName", "IsReport",
                        "AD_Workflow_ID", "AD_Form_ID", "AccessLevel", "EntityType"],
    "AD_Process_Para": ["AD_Process_Para_ID", "AD_Process_ID", "ColumnName", "Name", "Description", "Help", "SeqNo",
                        "AD_Reference_ID", "AD_Reference_Value_ID", "IsMandatory", "IsRange", "DefaultValue", "EntityType"],
    "AD_Form":         ["AD_Form_ID", "Name", "Description", "Help", "Classname", "AccessLevel", "EntityType"],
    "AD_InfoWindow":   ["AD_InfoWindow_ID", "Name", "Description", "Help", "AD_Table_ID", "EntityType"],
    "AD_Menu":         ["AD_Menu_ID", "Name", "Description", "Action", "IsSummary", "IsSOTrx", "AD_Window_ID", "AD_Process_ID",
                        "AD_Form_ID", "AD_Workflow_ID", "AD_InfoWindow_ID", "EntityType"],
    "AD_Tree":         ["AD_Tree_ID", "Name", "TreeType", "IsDefault"],
    "AD_TreeNodeMM":   ["AD_Tree_ID", "Node_ID", "Parent_ID", "SeqNo"],
    "AD_Workflow":     ["AD_Workflow_ID", "Value", "Name", "Description", "Help", "WorkflowType", "AD_Table_ID", "AD_WF_Node_ID", "EntityType"],
    "AD_WF_Node":      ["AD_WF_Node_ID", "AD_Workflow_ID", "Value", "Name", "Description", "Help", "Action", "DocAction",
                        "AD_Process_ID", "AD_Window_ID", "AD_Form_ID", "EntityType"],
    "AD_Message":      ["AD_Message_ID", "Value", "MsgText", "MsgTip", "MsgType", "EntityType"],
    "AD_SysConfig":    ["AD_SysConfig_ID", "Name", "Value", "Description", "ConfigurationLevel", "EntityType"],
}
# Tables without IsActive/AD_Client_ID filters that make sense
NO_FILTER = {"AD_TreeNodeMM"}
# translation tables: base table -> key column (other columns are discovered at run time)
TRL = {"AD_Window": "AD_Window_ID", "AD_Tab": "AD_Tab_ID", "AD_Field": "AD_Field_ID", "AD_Element": "AD_Element_ID",
       "AD_Process": "AD_Process_ID", "AD_Process_Para": "AD_Process_Para_ID", "AD_Ref_List": "AD_Ref_List_ID",
       "AD_Reference": "AD_Reference_ID", "AD_Menu": "AD_Menu_ID", "AD_Message": "AD_Message_ID",
       "AD_Form": "AD_Form_ID", "AD_Workflow": "AD_Workflow_ID", "AD_WF_Node": "AD_WF_Node_ID"}
TEXT_COLS = {"Name", "PrintName", "Description", "Help", "MsgText", "MsgTip", "PO_Name", "PO_Description", "PO_Help", "CommitWarning", "Placeholder"}


# ---------------------------------------------------------------- check
def cmd_check(a):
    src = Path(a.source)
    bad = 0
    for table, cols in QUERIES.items():
        f = next(src.rglob(f"I_{table}.java"), None)
        if not f:
            print(f"MISSING interface I_{table}.java"); bad += 1; continue
        real = set(re.findall(r'COLUMNNAME_\w+\s*=\s*"(\w+)"', f.read_text(errors="ignore")))
        missing = [c for c in cols if c not in real]
        if table not in NO_FILTER:
            missing += [c for c in ("IsActive", "AD_Client_ID") if c not in real]
        print(f"{'OK ' if not missing else 'BAD'} {table:16} {len(cols)} columns" + (f"  missing: {missing}" if missing else ""))
        bad += bool(missing)
    print(f"\n{len(QUERIES)} tables, {sum(map(len, QUERIES.values()))} columns, {bad} problems")
    sys.exit(1 if bad else 0)


# ---------------------------------------------------------------- extract
def connect(dsn):
    try:
        import psycopg
        return psycopg.connect(dsn)
    except ImportError:
        import psycopg2
        return psycopg2.connect(dsn)

def _py(v):
    """Decimal -> int/float, dates -> ISO text, so JSON keeps real types."""
    from decimal import Decimal
    if isinstance(v, Decimal):
        return int(v) if v == v.to_integral_value() else float(v)
    if hasattr(v, "isoformat"):
        return v.isoformat()
    return v

def rows(cur, sql, params=()):
    cur.execute(sql, params)
    names = [d[0] for d in cur.description]
    return [{n: _py(x) for n, x in zip(names, r)} for r in cur.fetchall()]

def cmd_extract(a):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    langs = [l for l in (a.lang or "").split(",") if l]
    con = connect(a.dsn or "")
    cur = con.cursor()
    cur.execute("SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY")
    data = {}
    for table, cols in QUERIES.items():
        where = "" if table in NO_FILTER else " WHERE AD_Client_ID=0 AND IsActive='Y'"
        sql = f"SELECT {', '.join(cols)} FROM {table}{where}"
        rs = rows(cur, sql)
        # psycopg lower-cases unquoted names; map back to dictionary spelling
        data[table] = [{c: r[c.lower()] if c.lower() in r else r.get(c) for c in cols} for r in rs]
        print(f"{table:16} {len(rs):>7} rows")
    trl = {}
    for lang in langs:
        trl[lang] = {}
        for base, key in TRL.items():
            t = f"{base}_Trl".lower()
            avail = [r["column_name"] for r in rows(cur, "SELECT column_name FROM information_schema.columns WHERE table_name=%s", (t,))]
            if not avail:
                continue
            want = [c for c in avail if c.lower() in {x.lower() for x in TEXT_COLS} | {key.lower(), "istranslated"}]
            rs = rows(cur, f"SELECT {', '.join(want)} FROM {t} WHERE AD_Language=%s AND IsActive='Y'", (lang,))
            trl[lang][base] = rs
        print(f"translations {lang}: " + ", ".join(f"{k} {len(v)}" for k, v in trl[lang].items()))
    con.close()
    (out / "ad.json").write_text(json.dumps(data, default=str, indent=1, ensure_ascii=False))
    for lang, d in trl.items():
        (out / f"ad_trl_{lang}.json").write_text(json.dumps(d, default=str, indent=1, ensure_ascii=False))
    print(f"written to {out}")


# ---------------------------------------------------------------- views
def clean(s):
    return " ".join(str(s).split()) if s else ""

def cmd_views(a):
    ad = json.loads(Path(a.ad).read_text())
    cm = json.loads(Path(a.codemap).read_text()) if a.codemap else {"types": [], "entities": {}}
    out = Path(a.out)
    by = lambda t, k: {r[k]: r for r in ad.get(t, [])}
    tables, columns, elements = by("AD_Table", "AD_Table_ID"), by("AD_Column", "AD_Column_ID"), by("AD_Element", "AD_Element_ID")
    refs, procs = by("AD_Reference", "AD_Reference_ID"), by("AD_Process", "AD_Process_ID")
    lists = collections.defaultdict(list)
    for r in ad.get("AD_Ref_List", []):
        lists[r["AD_Reference_ID"]].append(r)
    tabs_by_win = collections.defaultdict(list)
    for t in ad.get("AD_Tab", []):
        tabs_by_win[t["AD_Window_ID"]].append(t)
    fields_by_tab = collections.defaultdict(list)
    for f in ad.get("AD_Field", []):
        fields_by_tab[f["AD_Tab_ID"]].append(f)
    cols_by_table = collections.defaultdict(list)
    for c in ad.get("AD_Column", []):
        cols_by_table[c["AD_Table_ID"]].append(c)
    types = {t["fqn"]: t for t in cm["types"] if t.get("fqn")}
    simple = collections.defaultdict(list)
    for t in cm["types"]:
        simple[t["name"]].append(t["fqn"])

    links = {"callouts": [], "processes": [], "forms": [], "unresolved": []}
    def resolve_class(name):
        if not name: return None
        name = name.strip()
        if name in types: return name
        if name.startswith("@script:"): return None
        return (simple.get(name.rsplit(".", 1)[-1]) or [None])[0]

    # callouts: AD_Column.Callout holds "fqn.method; fqn.method"
    for c in ad.get("AD_Column", []):
        for part in filter(None, re.split(r"[;,]", c.get("Callout") or "")):
            part = part.strip()
            cls, _, meth = part.rpartition(".")
            fqn = resolve_class(cls)
            rec = {"table": tables.get(c["AD_Table_ID"], {}).get("TableName"), "column": c["ColumnName"], "callout": part,
                   "class": fqn, "method": meth}
            (links["callouts"] if fqn else links["unresolved"]).append(rec)
    for p in ad.get("AD_Process", []):
        fqn = resolve_class(p.get("Classname"))
        if p.get("Classname"):
            (links["processes"] if fqn else links["unresolved"]).append({"process": p["Value"], "name": p["Name"], "class": fqn or p["Classname"]})
    for f in ad.get("AD_Form", []):
        fqn = resolve_class(f.get("Classname"))
        if f.get("Classname"):
            (links["forms"] if fqn else links["unresolved"]).append({"form": f["Name"], "class": fqn or f["Classname"]})

    sizes = []
    (out / "window").mkdir(parents=True, exist_ok=True)
    for w in ad.get("AD_Window", []):
        L = [f"# Window: {w['Name']}", "", clean(w.get("Description")), "", clean(w.get("Help")), ""]
        for t in sorted(tabs_by_win[w["AD_Window_ID"]], key=lambda t: t["SeqNo"] or 0):
            tbl = tables.get(t["AD_Table_ID"], {})
            L += [f"## Tab: {'=> ' * int(t['TabLevel'] or 0)}{t['Name']} (`{tbl.get('TableName', '?')}`, level {t['TabLevel']})",
                  clean(t.get("Description")), clean(t.get("Help")), "", "| Field | Column | Description | Help |", "| --- | --- | --- | --- |"]
            for f in sorted(fields_by_tab[t["AD_Tab_ID"]], key=lambda f: f["SeqNo"] or 0):
                if f.get("IsDisplayed") not in ("Y", True):
                    continue
                col = columns.get(f["AD_Column_ID"], {})
                el = elements.get(col.get("AD_Element_ID"), {})
                central = f.get("IsCentrallyMaintained") in ("Y", True)
                desc = clean(el.get("Description") if central else f.get("Description"))
                hlp = clean(el.get("Help") if central else f.get("Help"))
                L.append(f"| {f['Name']} | `{col.get('ColumnName', '?')}` | {desc} | {hlp[:400]} |")
            L.append("")
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(L)) + "\n"
        safe = re.sub(r"[^\w-]+", "-", w["Name"]).strip("-").lower()
        (out / "window" / f"{safe}.md").write_text(text)
        sizes.append((f"window:{w['Name']}", len(text) // 4))

    (out / "process").mkdir(parents=True, exist_ok=True)
    paras = collections.defaultdict(list)
    for p in ad.get("AD_Process_Para", []):
        paras[p["AD_Process_ID"]].append(p)
    for p in ad.get("AD_Process", []):
        L = [f"# Process: {p['Name']} (`{p['Value']}`)", "", f"Class: `{p.get('Classname') or '-'}`", "",
             clean(p.get("Description")), "", clean(p.get("Help")), "", "| Parameter | Column | Mandatory | Description |", "| --- | --- | --- | --- |"]
        for q in sorted(paras[p["AD_Process_ID"]], key=lambda q: q["SeqNo"] or 0):
            L.append(f"| {q['Name']} | `{q['ColumnName']}` | {q['IsMandatory']} | {clean(q.get('Description'))} |")
        safe = re.sub(r"[^\w-]+", "-", p["Value"] or str(p["AD_Process_ID"])).strip("-").lower()
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(L)) + "\n"
        (out / "process" / f"{safe}.md").write_text(text)
        sizes.append((f"process:{p['Value']}", len(text) // 4))

    # entity enrichment: list values for list-type columns, callouts per column
    (out / "entity-ad").mkdir(parents=True, exist_ok=True)
    callouts_by_col = collections.defaultdict(list)
    for r in links["callouts"]:
        callouts_by_col[(r["table"], r["column"])].append(r["callout"])
    for tid, tbl in tables.items():
        L = [f"# Dictionary view: {tbl['TableName']}", "", f"{tbl['Name']}. {clean(tbl.get('Description'))}", "",
             "| Column | Reference | Mandatory | Callout | Values |", "| --- | --- | --- | --- | --- |"]
        for c in sorted(cols_by_table[tid], key=lambda c: c["ColumnName"].lower()):
            ref = refs.get(c.get("AD_Reference_Value_ID")) or refs.get(c.get("AD_Reference_ID")) or {}
            vals = ", ".join(f"{v['Value']}={v['Name']}" for v in sorted(lists.get(c.get("AD_Reference_Value_ID"), []), key=lambda v: v["Value"]))
            L.append(f"| `{c['ColumnName']}` | {ref.get('Name', '')} | {c['IsMandatory']} | {'; '.join(callouts_by_col[(tbl['TableName'], c['ColumnName'])])} | {vals[:300]} |")
        (out / "entity-ad" / f"{tbl['TableName']}.md").write_text("\n".join(L) + "\n")

    (out / "ad_links.json").write_text(json.dumps(links, indent=1))
    print(f"windows {sum(1 for s in sizes if s[0].startswith('window:'))} · processes {sum(1 for s in sizes if s[0].startswith('process:'))} · "
          f"tables {len(tables)}")
    print(f"links: callouts {len(links['callouts'])}, processes {len(links['processes'])}, forms {len(links['forms'])}, unresolved {len(links['unresolved'])}")
    big = sorted(sizes, key=lambda s: -s[1])[:5]
    print("largest views (≈ tokens): " + ", ".join(f"{n} {t:,}" for n, t in big))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("--source", required=True)
    e = sub.add_parser("extract"); e.add_argument("--dsn"); e.add_argument("--out", required=True); e.add_argument("--lang")
    v = sub.add_parser("views"); v.add_argument("--ad", required=True); v.add_argument("--codemap"); v.add_argument("--out", required=True)
    a = ap.parse_args()
    {"check": cmd_check, "extract": cmd_extract, "views": cmd_views}[a.cmd](a)

if __name__ == "__main__":
    main()
