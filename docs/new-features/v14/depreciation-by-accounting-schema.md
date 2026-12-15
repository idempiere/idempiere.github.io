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
3. Verify the **Period** derived from **Account Date**. When a new entry is saved, it picks up unlinked expenses for the same Accounting Schema, month, Tenant and Organization. These can include several Posting Types. In the **Records** tab, check the **Posting Type** on each line. Complete the entry only if all selected expenses belong in this close.
4. Run **Complete** (`CO`). When the document posts, review the accounting entries in the schema selected on the document.
5. If completion reports an earlier pending expense, check previous periods for the same asset, schema and posting type.

### Handle mixed posting types

The **Records** tab is read-only in the standard window, so you cannot unlink an individual expense there. Changing **Posting Type** on the header does not filter the lines. Deleting and recreating the entry for the same Organization, Accounting Schema and month can select the same expenses again.

If any expense belongs to another close, leave the entry as a draft. Ask the accounting administrator to review the affected depreciation workfiles and correct the source of any unintended expenses before you retry. If the different Posting Types are intentional and still share the same selection criteria, the standard window cannot close just one Posting Type. Complete the entry only after **Records** shows exactly the expenses you intend to post.

## Rebuild depreciation after an Asset Addition

If an Asset Addition changes the asset cost while an Accounting Schema is inactive, iDempiere deactivates the affected pending depreciation expenses. Reactivating the schema leaves those expenses inactive.

1. Reactivate the Accounting Schema.
2. Open **Asset => Asset Balances** and select the balance for that Accounting Schema. Run **Update depreciation** for that workfile to regenerate the expenses using the updated cost.
3. In the existing draft's **Records** tab, check that the regenerated expenses are present and verify the **Posting Type** on each line. If every intended expense is present and every selected line belongs in this close, complete the draft and stop here. If any line is unintended, follow [Handle mixed posting types](#handle-mixed-posting-types) before proceeding.
4. If the regenerated expenses are missing, handle the existing draft before creating a replacement.

   - To post its remaining expenses separately, verify that every line belongs in this close, then complete the draft and confirm that it posted.
   - To include its remaining expenses in the replacement, delete the existing draft. This releases the linked expenses for selection. Delete an empty draft as well.

5. If intended expenses still need to be posted after you handle the original draft, create a new **Post Depreciation Entry** with the same **Organization**, Accounting Schema, Posting Type and Account Date as that draft. In **Records**, verify that the regenerated expenses and any released expenses intended for this close are present. Before completing the replacement, check that every selected line belongs in this close, including its **Posting Type**.

## Migration impact

No database schema change or data migration is required.

See the [Fixed Assets overview](/docs/new-features/v1.0/fixed-assets).
