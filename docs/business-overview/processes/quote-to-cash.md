---
sidebar_position: 1
description: "The Quote to Cash process in iDempiere: quotations, Sales Orders, shipments, customer invoices and receipts."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Quote to Cash

Quote to Cash covers the path from a quotation to the money received: Sales Orders, shipments, customer invoices and receipts. It works together with Supply Chain Management and Customer Relationship Management. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

In systems organized by module, this is sales order processing and accounts receivable.

<div className="diagram">

![Flow from Quote to Sales Order, then to Customer Shipment and Customer Invoice. The payment rule of the invoice leads to Cash Book, Open Item or Payment, and the Payment is reconciled with the Bank Statement.](/img/docs/business-overview/quote-to-cash.svg)

</div>

## Quotations

- Create and print quotations from general or customer-specific price lists.
- Make a quotation "binding" to reserve inventory.
- Change a quotation at any time, and convert it to a Sales Order without entering the data again.

## Sales Orders

The Sales Order controls fulfilment. Shipments and invoices are generated from it. It can also raise Purchase Orders for items that the vendor ships directly to the customer.

The order type decides how the process runs:

| Order type | Behaviour |
| --- | --- |
| Standard Order | Checks availability, queues the order for the warehouse, and invoices it in the next invoice run or by the customer's invoice rules |
| Prepaid Order | Allows no shipment until the payment arrives |
| Point of Sale | The customer is at the counter with the goods. One document creates the stock movement, the invoice and the payment |

## Shipments

- Generate one or more shipments from the Sales Order, at once or automatically when stock becomes available.
- Items that are not available are back-ordered automatically.
- Ship straight from the shipment document, or require a pick and shipment confirmation before invoicing.
- Use confirmations to move goods from a receiving area to the storage areas where they become available.

## Customer invoices

Invoices follow the arrangement with the customer:

- after each shipment;
- when the order is completely shipped;
- by an invoice schedule for the customer, for example one summary invoice per day, week or month.

## Receipts

The payment rule on the Sales Order or invoice decides what is created:

| Payment rule | Result |
| --- | --- |
| Cash | A Cash Book entry |
| Credit card, check, direct debit | A payment against the bank account |

<!-- TODO: verify — Cash Journals were deprecated in iDempiere 1.0. Check what the Cash payment rule creates in iDempiere 14. -->

iDempiere supports merchant payment processors, for example Payflow Pro. <!-- TODO: verify — list the payment processors in iDempiere 14. -->

Open items are settled in three ways:

- by entering a payment, for example a received check or a direct debit;
- by a Cash Book entry, for example an invoice paid later from petty cash;
- while reconciling a bank statement, for example a bank transfer.

## Related pages

- [Open Item Management](./open-item-management.md)
- [Supply Chain Management](./supply-chain-management.md)
- [Business Partner](../../basic-functional/business-partner.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
