---
sidebar_position: 5
description: "How iDempiere handles several currencies, accounting schemas, taxes and costing methods, and why there is no single set of books."
tags: [functional, architecture]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Currencies, accounting and costing

This page explains how iDempiere supports several currencies, parallel accounting schemas, taxes and costing methods, for accountants and consultants. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

## Currencies

| Area | What iDempiere supports |
| --- | --- |
| Transactions | Transactions in a currency other than the accounting currency, revaluation for exchange rate changes, bank accounts in other currencies |
| Reporting | Translation of receivables and payables, as transactions or balances, for reporting |
| Accounting | Accounting for transactions in several currencies in parallel |

- Bank accounts in a foreign currency are balanced in that currency, not in the accounting currency.
- Currency precision and rounding rules are supported, for example for the euro.
- Price lists and a preferred currency per customer use the same functions. Transactions are never copied.
- A transaction can have one or more accounting currencies. There is no primary accounting currency, so you can start, switch or stop a currency easily.

Accounting in more than one currency is needed when translation would create unacceptable exchange gains and losses, for example with unstable currencies, or to remove euro rounding differences.

## Accounting schemas

An entity may need to account by several standards in parallel:

- accrual and cash-based accounting;
- different accounting standards, such as US GAAP, UK SAP or German HGB;
- different costing methods, such as Standard, Average or FIFO;
- different currencies.

A "set of books" is usually one combination of chart of accounts, calendar, accounting currency, accounting standard and costing method. Converting one set of books into another often fails: rounding differences, manual effort, a missing audit trail, delays, or missing detail.

iDempiere uses Accounting Schemas instead. An Accounting Schema combines:

- a chart of accounts;
- accrual or cash-based accounting;
- an accounting standard;
- a costing method;
- an accounting currency.

<div className="diagram">

![A transaction is stored once and posted by the accounting rules to Accounting Schema A and Accounting Schema B. Each schema combines a chart of accounts, accrual or cash-based accounting, an accounting standard, a costing method and an accounting currency.](/img/docs/business-overview/accounting-schemas.svg)

</div>

The calendar is not part of the Accounting Schema, because one schema can use several calendars. The calendar supports transactions: opening and closing periods, summary postings, allocations and data entry.

Because transactions and their accounting are kept apart:

- transaction data is not copied;
- you can add or stop an Accounting Schema at any time;
- accounting for past transactions can be generated;
- any attribute can be changed, and the accounting regenerated if needed;
- errors can be corrected and the accounting regenerated.

The accounting rules come from a rule engine. If the predefined rules are not enough, they can be extended by programming, for example for commitment accounting. See [IDocFactory](../../basic-development/plugin-development/plugin-doc-factory.md).

## Where the accounting book is

An accounting book is often defined as a chart of accounts, a calendar and a currency, with implied rules. iDempiere stores information at the lowest level, the transaction. Traditional reports are summaries of it, and the same data serves as a data warehouse for flexible reporting.

- Both the transaction date and the accounting date are kept. This supports revenue recognition for service contracts, and costs that belong to another period, such as next year's rent.
- With different accounting principles, such as accrual and cash, the accounting periods can differ. Report on either view.
- Accounting lines are created by rules, so there are no superfluous lines. Differences between methods, such as cash and accrual or two costing methods, are reconciled.

This bottom-up approach also meets Italian, French and Latin American accounting requirements without workarounds.

## Taxes

iDempiere supports sales tax and value added tax, including several taxes on one amount, for example a product tax plus a state tax as in Canada. The tax engine finds the right tax, amount and date from:

- the transaction date;
- the Product Category;
- the ship-from and ship-to locations;
- the invoice-from and invoice-to locations.

## Costing methods

Different costing methods give different financial results. iDempiere can use more than one, for example one for legal accounting and one for business decisions.

The costing method is set on the Accounting Schema:

- Standard Costing
- Average PO
- Average Invoice
- FIFO
- LIFO
- Last PO Price
- Last Invoice

### Standard costing

The system keeps a standard cost and accumulates the differences to the actual costs. Set new standard costs periodically, by hand or from the current average price, the last Purchase Order or a purchase price list.

- A receipt is posted at the standard cost.
- When the matched invoice is posted, the difference to the actual price goes to a standard cost variance account.
- Later product credit memos, early payment discounts and realized exchange differences go to the same account.

The balance of that account shows how close the standard cost is to the actual cost.

### Average costing

The cost is adjusted when products with a different cost are received.

- A receipt is posted at the current actual cost. Without one, the standard cost is used, and without that, the Purchase Order price.
- When the matched invoice is posted, the difference is posted and the cost adjusted.
- Later product credit memos, early payment discounts and realized exchange differences are posted to the product account.

If a product is sold before its invoice arrives, the costs of the receipt and the sale are not corrected afterwards. The adjusted cost applies to future transactions. <!-- TODO: verify — still true in iDempiere 14? -->

### FIFO and LIFO costing

FIFO and LIFO costing are supported together with average costing (Average PO and Average Invoice).

<!-- TODO: verify — describe how FIFO and LIFO cost layers work in iDempiere 14. -->

## Related pages

- [Performance Analysis](../processes/performance-analysis.md)
- [Accounting Schema](../../basic-functional/vocabulary.md#accounting-schema) in the Vocabulary
- [Information architecture](./information-architecture.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
