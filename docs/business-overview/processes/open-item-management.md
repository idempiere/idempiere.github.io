---
sidebar_position: 3
description: "How iDempiere settles open items for receivables and payables: payment rules, payments, allocation, bank statements and charges."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Open Item Management

Open Item Management covers the money side of receivables and payables: how invoices are paid, how payments are allocated, and how bank statements are reconciled. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

A payment rules processor creates payments automatically, based on the payment rule of each invoice.

<div className="diagram">

![The Invoice is synchronised with the Order. By payment rule it goes to the Cash Book, to unreconciled Payments or to Open Items. Payments are reconciled against the Bank Statement, Open Items are settled by a Payment, and Payment Allocation records discounts and write-offs.](/img/docs/business-overview/open-item-management.svg)

</div>

## Payment rules

The payment rule on the invoice decides what happens next. You can change it at any time, for example when the customer pays another way.

| Payment rule | What happens |
| --- | --- |
| Cash | An entry is made in the default Cash Book for that day |
| On Account (payment term) | The invoice stays open until it is paid. The payment term comes from the Business Partner unless you choose another one |
| Credit Card | The card is charged online. The invoice is marked as paid and the payment stays unreconciled until the bank statement |
| Check | After you choose the bank account, the check is entered, and processed online as an electronic check if enabled. The invoice is marked as paid and the check stays unreconciled |
| Direct Debit | Payment by direct debit transfer |

## Payments

A payment is created when the invoice is entered with a card, check or transfer, or you enter it later.

- One payment for one invoice with the exact amount needs no further step.
- Otherwise, allocate the payment: when it covers several invoices, when several payments cover one invoice, or when a discount was taken.

### Allocation

Allocation links one or more payments to one or more invoices or credit memos. Select the documents, then confirm the difference as a short payment, a discount or a write-off.

## Bank Statement

- Enter bank statements by hand, or load them from the electronic file of the bank.
- Reconcile payments in transit and bank charges.
- Create payments for direct debits that appear on the statement.

## Cash Book

<!-- TODO: verify — Cash Journals were deprecated in iDempiere 1.0 (cash is modeled with payments, see migration-notes/v1.0/functional-notes). Rewrite this section. -->

Petty cash transactions are recorded in the cash book. Invoices paid in cash are entered in the cash journal automatically. There is one cash journal per Organization per day.

The cash journal also records:

- general expenses and general revenue, for accounts defined in the cash book;
- petty cash differences;
- charges;
- cash payments of invoices to customers or from suppliers;
- transfers to and from a bank account.

To correct a processed cash journal, create a new cash journal with the correcting entries.

## Charges

A Charge records costs and revenues that are not products, such as freight, bank charges or interest.

- Each Charge points to a General Ledger account. Several Charges can share one account, for example "Copy Paper" and "Printer Cartridges" both posting to "Printing and Stationery".
- The context decides whether a Charge is revenue or expense: on a customer invoice it is revenue, on a vendor invoice it is expense. In the Cash Book a positive amount is revenue and a negative amount is a cost.
- A Charge has a tax category, which becomes the default tax on vendor invoice lines.
- A Charge can split its amount over several accounts by percentage.
- A default amount speeds up data entry. It has no currency: the document's currency applies.

## Related pages

- [Quote to Cash](./quote-to-cash.md)
- [Requisition to Pay](./requisition-to-pay.md)
- [Charge](../../basic-functional/vocabulary.md#charge) in the Vocabulary

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
