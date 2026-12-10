---
sidebar_label: Charge-based manual cost elements
sidebar_position: 9
description: Post non-material cost elements to a separate Charge offset account on Sales Shipments, Production, and Project Issues with exact historical reversals.
tags:
  - functional
  - technical
applies_to: ">=14"
last_reviewed: 2026-12-03
---

# Charge-based manual cost elements

**Goal:** Functional  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7231](https://idempiere.atlassian.net/browse/IDEMPIERE-7231)  
**Version:** iDempiere 14

## The problem

Previously, when a non-material Cost Element (such as Burden/M.Overhead, Overhead, Outside Processing, or Resource) was added to a Product's cost under non-Standard costing methods (such as Average PO, Average Invoice, FIFO, or LIFO), its amount was merged directly into `MCost.getCost(...)`.

This caused two accounting problems:

- The entire combined cost (material plus overhead) was credited to the Product Asset (Inventory) account instead of crediting a dedicated overhead or burden absorption account.
- The merged amount distorted Inventory valuation and `M_CostDetail` stock cost records, because non-material absorption costs were mixed into inventory value.

## What changed

Non-material Cost Elements can now be linked to a Charge (`M_CostElement.C_Charge_ID`). When a Charge is assigned, the cost element is calculated separately as a manual cost (`MCost.ManualCost`) and posted to the Charge's Expense account instead of the Product Asset account.

- **Cost Element window:** Added the Charge (`C_Charge_ID`) field on `M_CostElement`, displayed only when Costing Method (`CostingMethod`) is empty and Cost Element Type (`CostElementType`) is not Material (`M`). Saving a Cost Element with a Costing Method or Material type clears `C_Charge_ID`.
- **Separate manual cost calculation:** `MCost.getCost(...)` excludes charge-mapped Cost Elements so material inventory valuation and `M_CostDetail` reflect material cost only. `MCost.getManualCosts(...)` calculates each active charge-mapped Cost Element using either its fixed Current Cost Price (`CurrentCostPrice`) multiplied by quantity or its Percentage (`Percent`) of the material cost.
- **Document posting:** Charge-based manual costs are absorbed on:
  - **Sales Shipments (`Doc_InOut`):** Debits Product COGS for material plus manual costs, credits Product Asset for material cost only, and credits each Cost Element's Charge account for its manual cost. Supports Batch/Lot `MInOutLineMA` aggregation.
  - **Production (`Doc_Production`):** Credits each component's Product Asset for material cost, credits each component's Charge account for its manual cost, and rolls the combined material plus manual cost into the finished Product's BOM cost. Supports Batch/Lot `MProductionLineMA` aggregation.
  - **Project Issues (`Doc_ProjectIssue`):** Debits Project WIP or Project Asset for material plus manual costs, credits Product Asset (or Product Expense for services) for material cost, and credits each Charge account for its manual cost. Also includes manual costs in `C_Project.ProjectBalanceAmt` and stores the applied amount in `C_ProjectIssue.CostAmt`.
- **Exact historical reversals:** A new `M_ManualCostDetail` table records each posted manual cost entry (Cost Element, Charge, `C_ValidCombination_ID`, Accounting Date, amount, and quantity). Reversals of Shipments, Production, and Project Issues read the original `M_ManualCostDetail` rows, group by `C_ValidCombination_ID`, and reverse the original `Fact_Acct` entries via `FactLine.updateReverseLineSum(...)`. Changing `M_CostElement.C_Charge_ID` or cost rates after posting does not break or alter historical reversals.
- **Accounting reset and repost:** Deleting or resetting accounting facts (`Doc.deleteAcct()`, `FactAcctReset`) deletes the corresponding `M_ManualCostDetail` rows. Failed postings also clean up `M_ManualCostDetail` rows before returning.

:::note

Standard Costing (`S`) is unchanged and excluded from `MCost.getManualCosts(...)`. Non-material Cost Elements without a Charge (`C_Charge_ID IS NULL`) keep their existing behavior for backward compatibility.

:::

## How to set it up

1. Open the Charge window and create or select a Charge for overhead or burden absorption.
2. Go to the Charge => Accounting subtab and verify the Charge Expense (`Ch_Expense_Acct`) account combination for your Accounting Schema.
3. Open the Cost Element window.
4. Create a new Cost Element with Cost Element Type set to a non-material type (such as `Burden (M.Overhead)` or `Overhead`) and leave Costing Method empty.
5. Set the Charge (`C_Charge_ID`) field to the Charge from step 1 and save.
6. Open the Product Costs window and select the Product and Accounting Schema.
7. Go to the Product Costs => Product Costs subtab, add a cost record for the new Cost Element, and set either Current Cost Price (for a fixed per-unit amount) or Percentage (for a percentage of material cost).

![Cost Element with Charge](/img/docs/new-features/Cost_Element_Charge.png)

## Accounting examples

### Sales shipment

Suppose a Product has a material cost of 10.00 per unit (Average PO) and a Burden Cost Element mapped to Charge A with a fixed cost of 3.75 per unit. Shipping 2 units posts:

| Account | Debit | Credit |
| --- | --- | --- |
| Product COGS | 27.50 | 0.00 |
| Product Asset | 0.00 | 20.00 |
| Charge A Expense | 0.00 | 7.50 |

`M_CostDetail` records `-20.00` (material cost only), and `M_ManualCostDetail` records `7.50` against Charge A and its `C_ValidCombination_ID`. Reversing the shipment reverses the exact historical amounts and Charge A account combination even if Charge A or the Burden rate was later changed.

### Production

When a component with material cost 20.00 and manual burden 4.00 is consumed to produce a finished good, the component line credits Product Asset for 20.00 and Charge A Expense for 4.00, and the finished good receives a rolled-up BOM cost of 24.00.

### Project issue

When a Product with material cost 20.00 and manual overhead 6.40 is issued to a Project, Project WIP (or Project Asset) is debited 26.40, Product Asset is credited 20.00, and Charge A Expense is credited 6.40. `C_ProjectIssue.CostAmt` stores `26.40` so reversing the issue restores `C_Project.ProjectBalanceAmt` by the exact original amount.

## Technical notes

New and updated model and accounting APIs:

- `MCost.ManualCost`: Value object holding an `MCostElement` and its calculated `BigDecimal` amount.
- `MCost.getManualCosts(MProduct, int M_ASI_ID, MAcctSchema, int AD_Org_ID, BigDecimal materialCost, BigDecimal qty, String trxName)`: Calculates active charge-mapped manual costs for a Product.
- `ProductCost.getManualCosts(MAcctSchema, int AD_Org_ID, BigDecimal materialCost)` and `DocLine.getManualCosts(MAcctSchema, int AD_Org_ID, BigDecimal materialCost)`: Convenience wrappers for document posting classes.
- `DocLine.getTotalProductCosts(MAcctSchema, int AD_Org_ID, boolean zeroCostsOK)`: Returns material cost plus manual costs.
- `MManualCostDetail` (`M_ManualCostDetail` table): Stores posted manual cost details per `(C_AcctSchema_ID, AD_Table_ID, Record_ID, Line_ID, M_CostElement_ID)` with helper methods `build(...)`, `getByLine(...)`, `getByRecord(...)`, and `delete(...)`.
- `FactLine.updateReverseLineSum(...)`: Reverses summed original `Fact_Acct` amounts matching `Account_ID` and account combination dimensions, preserving distinct dimensions (such as `C_Activity_ID`) when multiple charges share the same `Account_ID`.
- `M_ProductionLine.ReversalLine_ID`: Links reversal production lines to their original lines (`MProduction.copyFrom(...)`).
- `C_ProjectIssue.CostAmt`: Stores the total issue cost (material plus manual cost) applied to `C_Project.ProjectBalanceAmt`.

## Migration impact

None for existing configurations. Existing non-material Cost Elements without a Charge (`C_Charge_ID IS NULL`) continue to behave as before.

## Related tickets

- [IDEMPIERE-7231](https://idempiere.atlassian.net/browse/IDEMPIERE-7231)
