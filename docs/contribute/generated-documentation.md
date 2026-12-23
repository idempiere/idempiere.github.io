---
sidebar_position: 20
description: How generated pages on this site stay in sync with the iDempiere code, and how to run, extend and review the docgen tool.
tags: [development]
applies_to: all
last_reviewed: 2026-11-20
---
# Generated documentation

Some pages on this site are generated from the iDempiere source code and checked against it. This page explains how that works, how to run the `docgen` tool and how to review its changes. It is for documentation contributors and maintainers. Applies to all iDempiere versions.

## How it works

The tool lives in `.docgen/` in this repository and reads a local clone of `idempiere/idempiere`.

1. **Extract.** It parses the Java code into a codemap: bundles, OSGi services, classes, model tables and their columns. Optionally it reads the Application Dictionary from a seeded database.
2. **Generate.** Reference pages such as [Order columns](../develop/reference/sales/order-columns.md) are written by scripts. Explanation pages such as [Sales Order lifecycle](../develop/reference/sales/sales-order-lifecycle.md) are written by an LLM from the code, following the prompts in `.docgen/experts/`.
3. **Verify.** Every class, method, table and column named on a generated page must exist in the code. The check also enforces the writing rules of the [documentation standards](./documentation-standards.md).
4. **Sync.** The `stale` command lists pages whose source changed structurally, so only those need an update. A contributor runs it and opens a pull request for review.

Generated text sits between `<!-- gen:start id=... -->` and `<!-- gen:end id=... -->` markers. The tool never changes text outside them, so you can add your own explanations, tips and examples around the generated blocks.

## Which pages are generated

`.docgen/manifest.yaml` lists every generated page with its generator, the source files it depends on and the codemap views it reads. A page whose source files change only inside method bodies is not regenerated. A new public method, a changed signature or a new column marks it stale.

## Run it locally

You need Python 3.11 or later and a clone of the iDempiere core next to this repository (`../idempiere`), or set `IDEMPIERE_SRC` to its path.

```bash
pip install -r .docgen/requirements.txt
npm run docgen -- all          # extract, refresh script pages, list stale pages, verify
npm run docgen -- stale        # only list stale pages
npm run docgen -- check        # lint generated and landing pages, then build the site
```

Read the Application Dictionary from your own seeded database:

```bash
export IDEMPIERE_DSN="host=localhost dbname=idempiere user=adempiere"
npm run docgen -- ad check     # validates the queries against the code, no database needed
npm run docgen -- ad extract
npm run docgen -- ad views
```

## Add a generated page

1. Add an entry to `.docgen/manifest.yaml` with the page path, `generator`, `source` globs and, for LLM pages, the `expert` and `views`.
2. Create the page from a [page template](./documentation-standards.md#page-templates) and add empty gen markers where the generated text goes.
3. Run `npm run docgen -- all`, write or generate the content, and run `npm run docgen -- verify` until it reports no errors.
4. Add the page to its area's overview page, then run `npm run docgen -- stale --update` and commit `.docgen/state` with the page.

## Review a docgen pull request

- Read the diff inside the gen markers. Check that the text matches what the code change did.
- Do not edit generated blocks by hand. Fix the expert prompt or the intent note in `.docgen/intent/` and let the next run regenerate the page.
- Check that `npm run docgen -- verify` and `npm run docgen -- check` passed.

## Reorganize the site

Moves of many pages use a plan in `.docgen/restructure/`. The tool moves the files, rewrites every internal link and adds redirects for the old URLs:

```bash
npm run docgen -- restructure --plan .docgen/restructure/<plan>.yaml --dry-run
```

Run it on a clean branch and build the site before you open the pull request.
