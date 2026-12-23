---
sidebar_position: 40
description: Which accounting facts a completed Sales Order posts in Doc_Order, when they are released by the shipment, and which settings control them.
tags: [development, functional]
applies_to: "14"
last_reviewed: 2026-12-23
---
# Sales Order accounting

This page explains the accounting entries that `org.idempiere.acct.doc.Doc_Order` creates for a Sales Order and how the shipment releases them. It is for implementers who configure accounting schemas and developers who change posting logic. Applies to iDempiere 14.

<!-- gen:start id=accounting -->

## How it works

A Sales Order does not post actual revenue. Revenue is posted by the invoice. `Doc_Order.createFacts` posts a sales commitment only, and only when the accounting schema enables it (`MAcctSchema.isCreateSOCommitment`). Without that setting a Sales Order creates no facts.

The commitment uses the posting type Commitment (`E` in `Fact_Acct.PostingType`), so it does not affect actual balances or standard financial reports.

| Line | Account | Debit | Credit |
| --- | --- | --- | --- |
| One per order line | Product revenue (`ProductCost.ACCTTYPE_P_Revenue`) | | Line source amount |
| One for the order | Commitment offset sales (`C_AcctSchema_GL.CommitmentOffsetSales_Acct`) | Total of the lines | |

If the commitment offset sales account is missing in the accounting schema, posting fails with `@NotFound@ @CommitmentOffsetSales_Acct@`.

## When the entries are released

The shipment releases the commitment. When a customer shipment is posted, `Doc_InOut` calls `Doc_Order.getCommitmentSalesRelease` for each shipment line, if the schema uses accrual accounting (`isAccrual`) and sales commitments (`isCreateSOCommitment`). The release posts the opposite entries: debit product revenue, credit commitment offset sales, with posting type Commitment. The amount uses the larger of the ordered and the shipped quantity (`getCommitmentsSales`), so a partial shipment also releases the full order line.

All order lines in one release must share a currency. Otherwise posting fails with "Different Currencies of Order Lines".

Voiding or re-activating the order deletes its facts (`MFactAcct.deleteEx`) and resets the Posted flag. See [Sales Order lifecycle](./sales-order-lifecycle.md).

## Configuration

| Setting | Where it is read | Effect |
| --- | --- | --- |
| `isCreateSOCommitment` | `Doc_Order.createFacts`, `Doc_InOut` | Turns sales commitment posting on |
| `isAccrual` | `Doc_InOut` | The shipment releases commitments only with accrual accounting |
| `C_AcctSchema_GL.CommitmentOffsetSales_Acct` | `Doc_Order` | Offset account for sales commitments, set on the schema's general ledger defaults. Required when commitments are on |

The field labels of these settings in the Accounting Schema window come from the Application Dictionary and are not listed here.

Purchase orders follow a different branch of the same method. They post purchase commitments and requisition reservations and update the last purchase price of the product.

<!-- gen:end id=accounting -->

## Related pages

- [Sales Order lifecycle](./sales-order-lifecycle.md)
- [Developing a plug-in document factory](/docs/develop/plugins/plugin-doc-factory)
