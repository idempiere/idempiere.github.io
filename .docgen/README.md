# docgen

Keeps docs.idempiere.org in sync with the iDempiere code and Application Dictionary. The public explanation is
[docs/contribute/generated-documentation.md](../docs/contribute/generated-documentation.md).

## Quick start

```bash
pip install -r .docgen/requirements.txt
npm run docgen -- all              # needs ../idempiere or IDEMPIERE_SRC
npm run docgen -- check            # lint docgen-owned pages and build the site
```

## Commands (`python3 -I .docgen/docgen.py <command>`)

| Command | What it does |
| --- | --- |
| `codemap` | Code to `out/codemap.json`, ranked `out/codemap.ranked.json`, views in `out/views/` |
| `ad check / extract / views` | Application Dictionary: validate queries, extract from `IDEMPIERE_DSN`, build views |
| `reference [--page id ...]` | Regenerate script pages (no LLM) |
| `stale [--update]` | Pages whose source changed structurally since `state/fingerprints.json`; `--update` accepts |
| `prompts` | One prompt bundle per stale LLM page in `out/prompts/` |
| `verify` | Symbols on generated pages exist in code; gen markers; style |
| `restructure --plan file [--dry-run]` | Move pages by a YAML plan, rewrite links, add redirects |
| `check [--no-build]` | Front matter, markdownlint and Vale on docgen pages, then `npm run build` |
| `all` | `codemap`, `reference`, `stale`, `prompts`, `verify` |

## Layout

| Path | Committed | What it is |
| --- | --- | --- |
| `docgen.py` | yes | The CLI |
| `config.yaml` | yes | Paths, dictionary settings |
| `requirements.txt` | yes | Python dependencies |
| `manifest.yaml` | yes | Page ↔ source ↔ expert mapping |
| `codemap-depth.yaml` | yes | How deep each kind of type goes into the codemap |
| `experts/` | yes | LLM expert prompts (`_common.md` applies to all) |
| `intent/` | yes | Human notes the code cannot provide |
| `restructure/` | yes | Reorganization plans, one file per reorganization |
| `scripts/` | yes | Extractors, generators, verifier, restructure |
| `state/` | yes | Accepted structural fingerprints, updated with each docgen pull request |
| `out/` | no | Generated codemap, views, dictionary data, prompt bundles |

CI: `.github/workflows/docgen.yml` (weekly, manual, or `repository_dispatch: idempiere-core-merged`). Needs the
`ANTHROPIC_API_KEY` secret for LLM pages; script pages and verification run without it.
