---
sidebar_position: 1
sidebar_label: Overview
description: "How iDempiere is organized around business processes, which processes it covers, and where to read about each one."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# How iDempiere is organized

This page gives a short map of the functional backbone of iDempiere, for evaluators, consultants and new team members. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

iDempiere is one integrated system for mid-sized organizations. It is organized around business processes, not departments, because in such companies one person often handles a whole process.

Sales, purchasing, CRM, the warehouse and accounting work on the same data. Nothing has to be copied or synchronized between modules.

## Business processes

| Process | What it covers |
| --- | --- |
| [Quote to Cash](./processes/quote-to-cash.md) | Quotations, Sales Orders, shipments, customer invoices and receipts |
| [Requisition to Pay](./processes/requisition-to-pay.md) | Requisitions, Purchase Orders, material receipts, vendor invoices and payments |
| [Open Item Management](./processes/open-item-management.md) | Payment rules, allocation, bank statements and charges |
| [Customer Relationship Management](./processes/customer-relationship-management.md) | Requests, marketing campaigns, profitability and self-service |
| [Partner Management](./processes/partner-management.md) | Leads, shared services and counter documents between Tenants |
| [Supply Chain Management](./processes/supply-chain-management.md) | Products, price lists, warehouses and stock movements |
| [Performance Analysis](./processes/performance-analysis.md) | Accounting, costing and reporting |
| [Manufacturing](./processes/manufacturing.md) | Bills of Material and production |

## One integrated system

Enterprise resource planning, customer relationship management and analytical processing work on the same source transactions. Each area has the information it needs for decisions, without deriving or copying it.

<div className="diagram">

![Three overlapping circles for Enterprise Resource Planning, Customer Relationship and Analytical Processing, with the source transaction where all three meet.](/img/docs/business-overview/functional-integration.svg)

</div>

Entering or viewing project information in transactions needs no extra steps. Exceptions, such as a vendor owing money or a customer needing a refund, need no special handling.

## Processes and traditional modules

If you know ERP systems organized by module, this table shows which iDempiere process covers each module.

| Traditional module | Quote to Cash | Requisition to Pay | Customer Management | Partner Management | Supply Chain | Performance Analysis |
| --- | :---: | :---: | :---: | :---: | :---: | :---: |
| General Ledger | | | | | | ✓ |
| Accounts Payable | | ✓ | | | ✓ | ✓ |
| Accounts Receivable | ✓ | | ✓ | | | ✓ |
| Purchase Order | | ✓ | ✓ | | ✓ | ✓ |
| Sales Order | ✓ | | ✓ | | ✓ | ✓ |
| Inventory Management | ✓ | ✓ | ✓ | | ✓ | ✓ |
| Fixed Assets | | | | | | ✓ |
| Customer Relationship Management | ✓ | | | | ✓ | |

## Key terms

The [Vocabulary](../basic-functional/vocabulary.md) page defines the terms these pages use, such as [Tenant](../basic-functional/vocabulary.md#tenant), [Organization](../basic-functional/vocabulary.md#organization) and [Business Partner](../basic-functional/vocabulary.md#business-partner).

One more term matters throughout: a **Document** is a transaction such as a sales invoice, a material receipt, a shipment, a payment to a supplier or a receipt from a customer. For each type of document you define the accounting it creates when it is processed.

## How it is built

- [Technical overview](./architecture/technical-overview.md): the technology stack and how iDempiere is deployed.
- [Application architecture](./architecture/application-architecture.md): the generated user interface, reporting and how transactions are processed.
- [Security](./architecture/security.md): roles and data access.
- [Information architecture](./architecture/information-architecture.md): Tenants, Organizations, dimensions and trees.
- [Currencies, accounting and costing](./architecture/currencies-accounting-costing.md): multi-currency, accounting schemas, taxes and costing methods.
- [Customization and interfaces](./architecture/customization-and-interfaces.md): how to tailor and integrate iDempiere.

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
