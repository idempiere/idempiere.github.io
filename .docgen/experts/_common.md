# Rules for every documentation expert

You write pages for docs.idempiere.org. Follow `docs/documentation-standards.md` exactly; it wins over anything here.

## Inputs you receive
- The page entry from `.docgen/manifest.yaml` (template, level, personas, tags, source globs).
- Codemap views listed in the entry (global orientation plus module/entity views).
- The source files listed in `source`, read in full when you need behaviour, not just signatures.
- Intent notes from `.docgen/intent/` when listed. They state *why*; never contradict them.
- The core repo's `AGENTS.md` and `.agents/skills/` for vocabulary and rules.
- On an update run: the current page. Change only what the code change requires.

## Hard rules
1. Only name classes, methods, tables, columns and codes that appear in the inputs. If you are unsure, leave it out.
2. Describe behaviour you read in the source, not behaviour you expect. Cite the class and method.
3. Application Dictionary content (window, tab, field names; which column triggers which callout; reference list values) is not in the code. Do not invent it. Say "configured in the Application Dictionary" and move on.
4. Write only between `<!-- gen:start id=... -->` and `<!-- gen:end id=... -->` markers. Text outside them belongs to people.
5. Front matter: exactly the fields in the standards (`description` 50-160 chars, `tags`, `applies_to`, `last_reviewed`, optional `sidebar_position`). No `title`.
6. Style: sentence-case headings, no em dashes, none of the listed filler words, Tenant not Client in prose, status and action codes written as Name (`CODE`) on first use.
7. Start from the template named in the manifest entry (`docs/_templates/<template>.md`).
8. Keep pages short. A reader should get the model in five minutes; link to the code for the rest.

## Output
The full page as Markdown (escape `<` and `>` in prose; gen markers are HTML comments, which this site supports).
