---
sidebar_position: 7
description: "How iDempiere creates accounting entries from documents, and how reporting, manual journals and distributions analyze the results."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Performance Analysis

Performance Analysis covers accounting and costing: how documents create accounting entries, and how you report on them. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

In systems organized by module, this is the general ledger, reporting, and every module that creates accounting entries.

<div className="diagram">

![Transactions and manual journals go through the accounting engine, using the accounting defaults, to create accounting entries. These feed a multi-dimensional accounting cube used for revaluation, restatement and allocation. The report viewer reads the cube, reporting views and documents, supports drill across and drill down, and outputs to files or a printer. SQL tools read the business views.](/img/docs/business-overview/performance-analysis.svg)

</div>

## Accounting rules

Accounting entries are created automatically from rules for each document type. You can extend the rules.

- The rules define the accounts for each group of transactions a document creates.
- Users enter most transactions without knowing any account numbers.
- Manual entries can add postings of type actual, budget or statistical.

## Reporting and analysis

- Create reports for every document type. Define layout, sequence, labels, format and totals, and give access by role or Organization.
- Drill down to related details, for example from an order to its Business Partner, or drill across to related documents, for example from an order to its invoices or shipments.
- Any data you see on screen can be printed or exported with a report format you define.
- For entries with several dimensions, choose the dimensions to report on.
- Export to formats for spreadsheets and word processors.
- Report views give summaries and analysis. Business views let external SQL tools, such as OLAP viewers, read the data. You can add or extend views.

## Manual journals

Most accounting entries come from documents, so a transaction is posted to every accounting schema. A manual journal posts to one specific accounting schema.

- Auto-reversing journals are supported.
- Recurring documents create standing journals, and any other recurring document.

## General Ledger distributions

A distribution rule spreads the amount a document posts to one account over several General Ledger accounts.

## Related pages

- [Currencies, accounting and costing](../architecture/currencies-accounting-costing.md)
- [Application architecture](../architecture/application-architecture.md), for drill-down and report customization
- [Accounting Schema](../../basic-functional/vocabulary.md#accounting-schema) in the Vocabulary

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
