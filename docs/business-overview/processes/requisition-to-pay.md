---
sidebar_position: 2
description: "The Requisition to Pay process in iDempiere: requisitions, Purchase Orders, material receipts, vendor invoices and payments."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Requisition to Pay

Requisition to Pay covers purchasing, from the requisition to the payment of the vendor: Purchase Orders, material receipts, vendor invoices and payments. It works together with Supply Chain Management. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

In systems organized by module, this is purchasing and accounts payable.

<div className="diagram">

![Flow from Requisition to Purchase Order. Vendor Invoice and Material Receipt are created from the Purchase Order and matched with it and with each other. The payment rule of the invoice leads to Cash Book, Open Item or Payment, and the Payment is reconciled with the Bank Statement.](/img/docs/business-overview/requisition-to-pay.svg)

</div>

## Requisitions

- Raise requisitions automatically from the material replenishment report, or enter them by hand.
- A sample workflow requires approval for requisitions over $100. It shows how a document workflow can be set up.
- Approved requisitions appear in a report, from which you raise Purchase Orders.

Purchase Orders can also be generated from the replenishment report.

<!-- TODO: verify — iDempiere 14 has a "Create PO from Requisition" process; update this section. -->

## Purchase Orders

- Generate Purchase Orders from the replenishment report, consolidated if needed, or enter them by hand.
- Two-way and three-way matching compares the order with receipts and invoices.
- Matched Purchase Orders close automatically. They stay available in reports.

## Material Receipts

- A material receipt records the goods received.
- It is matched to the Purchase Order or the vendor invoice.
- Create it from the Purchase Order or the vendor invoice to avoid entering the data again.

## Vendor invoices

- Enter the vendor invoice from the vendor's document, or create it from the Purchase Order or the material receipt, for example as a Recipient Created Tax Invoice.
- When goods and invoice arrive together, create the material receipt from the invoice.

## Payments

- Payments follow the payment terms, so you can take payment discounts.
- Pay by direct debit, by printed check or by credit card. Card details can be recorded on the Purchase Order or invoice.

## Related pages

- [Open Item Management](./open-item-management.md)
- [Supply Chain Management](./supply-chain-management.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
