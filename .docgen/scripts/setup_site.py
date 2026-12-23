#!/usr/bin/env python3
"""Site edits that go with the 2026-11 Diátaxis restructure. Safe to run more than once.

Run from the repository root AFTER restructure.py:
  python3 -I .docgen/scripts/setup_site.py

Each edit is skipped when already applied. An edit whose anchor text is not found is reported as
MANUAL, so a repository that differs from upstream gets a clear to-do list instead of a broken file.
"""
import json, re, sys
from pathlib import Path

done, skipped, manual = [], [], []

def edit(path, name, apply):
    p = Path(path)
    if not p.exists():
        manual.append(f"{path}: file not found ({name})"); return
    text = p.read_text()
    result = apply(text)
    if result is None:
        manual.append(f"{path}: {name}")
    elif result == text:
        skipped.append(f"{path}: {name}")
    else:
        p.write_text(result); done.append(f"{path}: {name}")

def replace_once(old, new, already):
    def f(text):
        if already in text:
            return text
        if old not in text:
            return None
        return text.replace(old, new, 1)
    return f

# ---------------------------------------------------------------- docusaurus.config.js
GEN = """          // Group the release folders (which keep their URLs) under the Releases area.
          sidebarItemsGenerator: async ({defaultSidebarItemsGenerator, ...args}) => {
            const items = await defaultSidebarItemsGenerator(args);
            if (args.item.dirName !== '.') return items;
            const releaseLabels = ['New features', 'Release changelogs', 'Migration notes'];
            const releases = items.find((i) => i.type === 'category' && i.label === 'Releases');
            if (!releases) return items;
            const moved = items.filter((i) => i.type === 'category' && releaseLabels.includes(i.label));
            releases.items = [...(releases.items || []), ...moved];
            return items.filter((i) => !moved.includes(i));
          },
"""
def sidebar_gen(text):
    if "sidebarItemsGenerator" in text:
        return text
    m = re.search(r"^(\s*)sidebarPath:.*\n", text, re.M)
    if not m:
        return None
    return text[:m.end()] + GEN + text[m.end():]
edit("docusaurus.config.js", "group releases in the sidebar (sidebarItemsGenerator)", sidebar_gen)

def navbar(text):
    if "to: '/docs/start-here', position: 'left', label: 'Start here'" in text:
        return text
    m = re.search(r"\n(\s*)\{\s*\n\s*type: 'docSidebar',[^}]*\},", text)
    if not m:
        return None
    ind = m.group(1)
    block = m.group(0)
    new = f"\n{ind}{{to: '/docs/start-here', position: 'left', label: 'Start here'}}," + block + \
          f"\n{ind}{{to: '/docs/releases', position: 'left', label: 'Releases'}},"
    return text.replace(block, new, 1)
edit("docusaurus.config.js", "navbar: Start here and Releases", navbar)

FOOTER = """              {label: 'Start here', to: '/docs/start-here'},
              {label: 'Use iDempiere', to: '/docs/use'},
              {label: 'Configure and implement', to: '/docs/configure'},
              {label: 'Install and operate', to: '/docs/operate'},
              {label: 'Develop', to: '/docs/develop'},
              {label: 'Contribute', to: '/docs/contribute'},
              {label: 'Releases', to: '/docs/releases'},"""
def footer(text):
    if "{label: 'Use iDempiere', to: '/docs/use'}" in text:
        return text
    m = re.search(r"title: 'Docs',\s*items: \[\n(.*?)\n(\s*)\],", text, re.S)
    if not m:
        return None
    return text[:m.start(1)] + FOOTER + text[m.end(1):]
edit("docusaurus.config.js", "footer: links to the new areas", footer)

def llms(text):
    if "'start-here/**'," in text:
        return text
    if "includeOrder" not in text:
        return text  # plugin not configured: nothing to do
    t = text.replace("'basic-development/plugin-development/**',", "'start-here/**',\n          'develop/plugins/**',")
    t = t.replace("'basic-installation/**',", "'operate/**',\n          'develop/**',\n          'configure/**',\n          'use/**',")
    return t if t != text else None
edit("docusaurus.config.js", "llms.txt include order", llms)

def llms_desc(text):
    new = "'Documentation for iDempiere, an open source ERP: reading paths per role, daily use, configuration, installation and operation, OSGi plug-in development, 2Pack, a technical reference and release notes.',"
    if new in text or "docusaurus-plugin-llms" not in text:
        return text
    t = re.sub(r"'Documentation for iDempiere, an open source ERP:[^']*',", new, text, count=1)
    return t if t != text else None
edit("docusaurus.config.js", "llms.txt description", llms_desc)

# ---------------------------------------------------------------- home page
PATHS = """const PATHS = [
  {label: 'Business users', title: 'Use iDempiere', to: '/docs/start-here/for-business-users',
    description: 'Log in, work with windows and records, and learn the basic vocabulary.'},
  {label: 'Implementers', title: 'Configure and implement', to: '/docs/start-here/for-implementers',
    description: 'Set up iDempiere for an organization: settings, languages, widgets and plug-ins.'},
  {label: 'Administrators', title: 'Install and operate', to: '/docs/start-here/for-administrators',
    description: 'Install with Docker or the installers, secure the server and upgrade it.'},
  {label: 'Developers', title: 'Develop plug-ins', to: '/docs/start-here/for-developers',
    description: 'Build OSGi plug-ins, ship them with 2Pack and look up how core works.'},
  {label: 'Contributors', title: 'Contribute', to: '/docs/start-here/for-contributors',
    description: 'Report bugs, contribute code, review, translate and write documentation.'},
  {label: 'Releases', title: 'What changed', to: '/docs/releases',
    description: 'New features, migration notes and changelogs for every version.'},
];

"""
def home(text):
    if "const PATHS" in text:
        return text
    t = text
    t = t.replace("import HomepageFeatures from '@site/src/components/HomepageFeatures';", "import CardGrid from '@site/src/components/CardGrid';")
    t = re.sub(r'to="/docs/introduction">\s*\n(\s*)Get Started', r'to="/docs/start-here">\n\1Start here', t)
    t = re.sub(r"(\n\s*)<HomepageFeatures />", r'\1<h2 className="text--center">What do you want to do?</h2>\1<CardGrid items={PATHS} />', t)
    t = t.replace("      <main>\n", '      <main className="container margin-vert--lg">\n', 1)
    t = t.replace("export default function Home() {", PATHS + "export default function Home() {", 1)
    demo = '''          <Link
            className="button button--outline button--lg"
            style={{marginLeft: '0.75rem', color: '#fff', '--ifm-button-border-color': '#fff'}}
            href="https://demo.globalqss.com/webui/">
            Try the demo
          </Link>
'''
    t = re.sub(r"(\n\s*Start here\n\s*</Link>\n)", lambda m: m.group(1) + demo, t, count=1)
    if "CardGrid items={PATHS}" not in t or 'to="/docs/start-here"' not in t:
        return None
    return t
edit("src/pages/index.js", "home page: Start here button, demo button, role cards", home)

# ---------------------------------------------------------------- package.json
def pkg(text):
    j = json.loads(text)
    s = j.setdefault("scripts", {})
    want = {"docgen": "python3 -I .docgen/docgen.py", "docgen:all": "python3 -I .docgen/docgen.py all",
            "docgen:verify": "python3 -I .docgen/docgen.py verify", "docgen:check": "python3 -I .docgen/docgen.py check"}
    if all(s.get(k) == v for k, v in want.items()):
        return text
    s.update(want)
    return json.dumps(j, indent=2, ensure_ascii=False) + "\n"
edit("package.json", "npm scripts for docgen", pkg)

# ---------------------------------------------------------------- AGENTS.md
AGENTS = """The structure follows Diátaxis (tutorials, how-to guides, concepts, reference) inside areas organized by role:

- `docs/start-here/` — Landing page and one reading path per persona (position 10)
- `docs/use/` — Daily use of the web client, for business users (position 20)
- `docs/configure/` — System Configurator, localization, widgets, available plug-ins, for implementers (position 30)
- `docs/operate/` — Docker, installers, post installation, upgrades, for administrators (position 40)
- `docs/develop/` — Development setup, plug-ins, 2Pack, technical reference, for developers (position 50)
- `docs/contribute/` — Contributing to core, documentation standards (position 60)
- `docs/releases/` — Releases landing page. `docs/new-features/`, `docs/migration-notes/` and `docs/release-changelogs/` keep their folders and URLs; `sidebarItemsGenerator` in `docusaurus.config.js` groups them under Releases in the sidebar.

Each area has an `index.md` that lists its pages grouped by page type. Add a new page to that list when you create it. When you move a page, add a redirect in `redirects.js`. Generated pages and the docgen tool are described in `.docgen/README.md`."""
def agents(text):
    if "docs/start-here/" in text:
        return text
    m = re.search(r"- `docs/basic-installation/`.*?(?=\n\n)", text, re.S)
    if not m:
        return None
    return text[:m.start()] + AGENTS + text[m.end():]
edit("AGENTS.md", "content structure section", agents)

# ---------------------------------------------------------------- moved pages
edit("docs/contribute/documentation-standards.md", "example paths",
     lambda t: t.replace("docs/basic-development/plugin-development/", "docs/develop/plugins/"))

def about(text):
    t = text
    if "applies_to:" not in t:
        t = re.sub(r"\nsidebar_position: \d+\n---", "\nsidebar_position: 60\ntags: [functional]\napplies_to: all\nlast_reviewed: 2026-11-20\n---", t, count=1)
    t = t.replace("## Why iDempiere\n- ", "## Why iDempiere\n\n- ")
    t = re.sub(r"## Try iDempiere online\n(?:\n)?(- \[.*\]\(.*\)\n?)+",
               "## Try iDempiere online\n\n- [iDempiere 13 stable](https://demo.globalqss.com/webui/)\n"
               "- [iDempiere 14 development build](https://test.idempiere.org/webui/)\n"
               "- [iDempiere 14 development build with Oracle](https://test-oracle.idempiere.org/webui/)\n", t, count=1)
    return t
edit("docs/start-here/about-these-docs.md", "front matter, blank lines, current demo links", about)

print(f"applied {len(done)}, already done {len(skipped)}, manual {len(manual)}")
for d in done: print("  done   ", d)
for m in manual: print("  MANUAL ", m)
sys.exit(1 if manual else 0)
