#!/usr/bin/env python3
"""Generate (or refresh) the column reference part of an entity page. No LLM.

Reads the generated I_<Table>.java interface, which carries the Application
Dictionary name and description of every column, and writes a Markdown table
between the gen markers of the target page. Text outside the markers is kept.

Usage:
  python3 -I gen_entity_reference.py <idempiere_clone> <page.md> <Table> [<Table> ...]
"""
import re, sys
from pathlib import Path

SRC, PAGE, TABLES = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
STANDARD = {"AD_Client_ID", "AD_Org_ID", "Created", "CreatedBy", "Updated", "UpdatedBy", "IsActive"}
GETTER = re.compile(r"/\*\*((?:(?!\*/).)*?)\*/\s*public\s+([\w.<>\[\]]+)\s+(get|is)(\w+)\s*\(\)", re.S)
COLNAME = re.compile(r'COLUMNNAME_(\w+)\s*=\s*"(\w+)"')

def type_label(java_type, col):
    if col.endswith("_ID") and java_type == "int": return "ID"
    if col.endswith("_UU"): return "UUID"
    return {"int": "Integer", "String": "String", "boolean": "Yes/No", "BigDecimal": "Number",
            "Timestamp": "Date"}.get(java_type.rsplit(".", 1)[-1], java_type.rsplit(".", 1)[-1])

def clean(text):
    text = " ".join(re.sub(r"^\s*\*\s?", "", text, flags=re.M).split())
    return text.replace("|", "\\|").replace("—", ", ").replace("<", "&lt;").replace(">", "&gt;")

def section(table):
    f = next(SRC.rglob(f"I_{table}.java"))
    s = f.read_text(errors="ignore")
    rows = {}
    for doc, jtype, prefix, col in GETTER.findall(s):
        if prefix == "is" and ("Is" + col) in dict(COLNAME.findall(s)):
            col = "Is" + col
        if col in rows or col not in dict(COLNAME.findall(s)):
            continue
        doc = " ".join(re.sub(r"^\s*\*\s?", "", doc, flags=re.M).split())
        doc = re.sub(r"^Get\s+", "", doc)
        name, _, desc = doc.partition(". ")
        name = name.rstrip(".")
        rows[col] = (type_label(jtype, col), clean(name), clean(desc))
    all_cols = [c for c, _ in COLNAME.findall(s)]
    missing = [c for c in all_cols if c not in rows and c not in STANDARD]
    rel = f.relative_to(SRC).as_posix()
    out = [f"## `{table}` columns", "",
           f"Source: `{rel}` ({len(all_cols)} columns, standard audit columns not listed).", "",
           "| Column | Name | Type | Description |", "| --- | --- | --- | --- |"]
    for col in sorted(rows, key=str.lower):
        if col in STANDARD:
            continue
        t, n, d = rows[col]
        out.append(f"| `{col}` | {n} | {t} | {d or ' '} |")
    if missing:
        out += ["", "Columns without a getter in the interface: " + ", ".join(f"`{c}`" for c in missing) + "."]
    return out

body = []
for t in TABLES:
    body += section(t) + [""]
block = "<!-- gen:start id=columns -->\n\n" + "\n".join(body).rstrip() + "\n\n<!-- gen:end id=columns -->"
text = PAGE.read_text()
new = re.sub(r"<!-- gen:start id=columns -->.*?<!-- gen:end id=columns -->", lambda m: block, text, flags=re.S)
if new == text and "gen:start id=columns" not in text:
    sys.exit(f"{PAGE}: no gen:start id=columns marker")
PAGE.write_text(new)
print(f"{PAGE}: columns refreshed for {', '.join(TABLES)}")
