---
sidebar_label: Depreciation by accounting schema
sidebar_position: 2
description: Close depreciation for one accounting schema while earlier expenses remain pending in a different schema.
tags: [functional]
applies_to: ">=14"
last_reviewed: 2026-12-09
---

# Close depreciation by accounting schema

:::warning Not yet in a stable release

This change has been merged into the iDempiere 14 development branch (`master`).

:::

**Goal:** Functional  
**Developer:** [Carlo Gonzalez](https://github.com/Carl0gonzalez)  
**Feature Ticket:** [IDEMPIERE-7235](https://idempiere.atlassian.net/browse/IDEMPIERE-7235)  
**Version:** iDempiere 14 (development branch)

**Core pull request:** [idempiere/idempiere#3512](https://github.com/idempiere/idempiere/pull/3512)

## The problem

When an asset had depreciation in several Accounting Schemas, an earlier unprocessed expense in one schema could block completion in another schema. This could happen after retiring a schema if it still held pending expenses.

## What changed

- Post Depreciation Entry checks earlier pending expenses for the same Asset, Posting Type and Accounting Schema. An earlier pending expense in that schema still blocks completion.
- An inactive Accounting Schema cannot be used to complete a depreciation entry or process an individual depreciation expense.
- **Update depreciation** skips workfiles for inactive schemas, reports the reason and preserves any existing pending expenses in those schemas.
- Asset Addition, Asset Transfer and Asset Disposal continue to check earlier pending depreciation across Accounting Schemas.

## Close depreciation for an active schema

1. Open the Post Depreciation Entry window.
2. Select the active Accounting Schema, the Posting Type and the Period.
3. Run **Complete**. When the document posts, review the accounting entries in the schema selected on the document.
4. If completion reports an earlier pending expense, check previous periods for the same asset, schema and posting type.

## Migration impact

Existing pending expenses are preserved. No schema change or data migration is required.

See the [Fixed Assets overview](/docs/new-features/v1.0/fixed-assets).
