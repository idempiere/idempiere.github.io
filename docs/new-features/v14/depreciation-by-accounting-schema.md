---
sidebar_label: Depreciation by accounting schema
sidebar_position: 10
description: Close depreciation for one accounting schema while earlier expenses remain pending in a different schema.
tags: [functional]
applies_to: ">=14"
last_reviewed: 2026-12-09
---

# Close depreciation by accounting schema

Use the Post Depreciation Entry window to close depreciation for one Accounting Schema while earlier expenses remain pending in another schema.

**Goal:** Functional  
**Developer:** [Carlo Gonzalez](https://github.com/Carl0gonzalez)  
**Feature Ticket:** [IDEMPIERE-7235](https://idempiere.atlassian.net/browse/IDEMPIERE-7235)  
**Version:** iDempiere 14

**Core pull request:** [idempiere/idempiere#3512](https://github.com/idempiere/idempiere/pull/3512)

## The problem

When an asset had depreciation in several Accounting Schemas, an earlier unprocessed expense in one schema could block completion in another schema. This could happen after retiring a schema if it still held pending expenses.

## What changed

- Post Depreciation Entry checks earlier pending expenses for the same Asset, Posting Type and Accounting Schema. An earlier pending expense in that schema still blocks completion.
- An inactive Accounting Schema cannot be used to complete a depreciation entry or process an individual depreciation expense.
- **Update depreciation** skips workfiles for inactive Accounting Schemas and leaves their pending expenses in place. For a single workfile marked for depreciation, the process reports when its Accounting Schema is inactive. A workfile with **Depreciate** cleared returns `Processed #0`. With **All Assets** selected, the result shows only the number of workfiles rebuilt.
- Asset Addition, Asset Transfer and Asset Disposal continue to check earlier pending depreciation across Accounting Schemas.

## Close depreciation for an active schema

1. Open the Post Depreciation Entry window.
2. Select the active Accounting Schema and the Posting Type. Set **Account Date** to a date in the month you intend to close, then save.
3. Verify the **Period** derived from **Account Date** and confirm that it is open for the document type and Organization. When a new entry is saved, it picks up unlinked expenses for the same Accounting Schema, month, Tenant and Organization. These can include several Posting Types. In the **Records** tab, verify that every selected expense is active and belongs in this close. Check the **Posting Type** on each line against the header, which supplies the Posting Type for the accounting entries.
4. Run **Complete** (`CO`). When the document posts, review the accounting entries in the schema selected on the document.
5. If completion reports an earlier pending expense, check previous periods for the same asset, schema and posting type.

### Handle mixed posting types

The **Records** tab is read-only in the standard window, so you cannot unlink an individual expense there. Changing **Posting Type** on the header does not filter the lines. Deleting and recreating the entry for the same Organization, Accounting Schema and month can select the same expenses again.

If any expense belongs to another close, leave the entry as a draft. Ask the accounting administrator to review the affected depreciation workfiles and correct the source of any unintended expenses before you retry. If the different Posting Types are intentional and still share the same selection criteria, the standard window cannot close just one Posting Type. If correcting the workfiles regenerates intended expenses, follow [Select the regenerated expenses](#select-the-regenerated-expenses) before retrying.

## Rebuild depreciation after an Asset Addition

If an Asset Addition or its reversal changes the cost of an existing Asset while an Accounting Schema is inactive, iDempiere deactivates affected pending depreciation expenses from the workfile's current period onward. Reactivating the schema leaves those expenses inactive.

1. Reactivate the Accounting Schema.
2. Before creating or completing an entry, rebuild every affected workfile whose expenses can be selected for the close. In **Asset => Asset Balances**, select each affected Asset's balance for the Accounting Schema and run **Update depreciation** on that workfile. Include all affected workfiles for the entry's Tenant, Organization, Accounting Schema and month, including workfiles for another Posting Type whose expenses can be selected.
3. Follow [Select the regenerated expenses](#select-the-regenerated-expenses) for the month you intend to close.

### Select the regenerated expenses

Saving an unchanged draft or running **Complete** (`CO`) keeps its current selection. To pick up regenerated expenses that are unlinked, save a new entry.

Before completing an existing or new entry, check **Records** for all expenses intended for that entry and verify that every selected line is active and belongs in the close. If an inactive expense is still selected after rebuilding, leave the entry as a draft and review the expense's workfile and its current period before retrying.

- **If no draft exists for the close**, create an entry using [Close depreciation for an active schema](#close-depreciation-for-an-active-schema). Use the Tenant, Organization and Accounting Schema of the workfiles being closed, and set **Account Date** for the intended month. Verify that the regenerated expenses are present in **Records** before completing.
- **If a draft exists**, check its **Records** tab for the regenerated expenses and verify the **Posting Type** on each line. Complete the existing draft and stop here if it contains every intended expense and every selected line belongs in this close. If it contains unintended expenses, follow [Handle mixed posting types](#handle-mixed-posting-types) before completing either entry.
- **If the existing draft is missing regenerated expenses**, either complete and post its remaining lines separately if every line belongs in this close, or delete the draft to release its linked expenses. Delete an empty draft as well. If intended expenses remain unposted, save a replacement **Post Depreciation Entry** with the same **Organization**, **Accounting Schema**, **Posting Type** and **Account Date** as the original draft. Check that **Records** contains the regenerated expenses and any released expenses intended for the close. Complete the replacement only if every selected line belongs in this close.

## Migration impact

No database schema change or data migration is required.

See the [Fixed Assets overview](/docs/new-features/v1.0/fixed-assets).
