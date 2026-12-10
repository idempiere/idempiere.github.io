---
sidebar_position: 2
description: "The design principles of iDempiere: the dictionary-generated user interface, smart reporting, safe-fail transactions, help and scalability."
tags: [functional, architecture]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Application architecture

This page explains the design principles behind iDempiere and what they mean for users: the generated user interface, reporting, safe-fail transactions, help and scalability. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

Business applications live for many years and keep gaining functionality. If an application is not designed for that, it becomes unstable as features are added. iDempiere follows these principles to stay maintainable:

- Model-View-Controller (MVC), which separates data, presentation and control.
- Asynchronous decoupling of processes through messages.
- An explicit rule engine for complex logic.
- Safe-fail transactions and recovery.

Every object is as independent as possible from other objects, including in its transactions. The architecture goes back to Compiere, the predecessor of iDempiere. Its first versions were designed in the mid-1980s in Smalltalk. Other roots go back to the "Next Generation" project of ADV/Org, which was similar to SAP's original R/3 project.

## Generated user interface

The user interface is generated at runtime from the Application Dictionary:

- Every window works the same way, so users find their way in unfamiliar areas quickly.
- Administrators change layouts and create windows without code. Users see the new window the next time they open it.
- The ZK Web UI runs in any modern browser, with nothing to install. See [Window handling](../../basic-functional/window-handling.md).

Because the dictionary knows the structure and dependencies of the data:

- **Zoom:** from any list of values, users with access open the window where the data is maintained, for example to add a customer while entering an order.
- **Info windows:** show more than a name, such as the address and credit line of a customer, or prices, margin and availability of a product. Results can be sorted, and several records selected.
- **Queries:** narrow the records in a window with one or more criteria, query-by-example style.
- **Defaults:** every user can set default values. Users with permission can tailor window layouts.

## Reporting

Reporting is built on the Application Dictionary, so the report viewer knows how the data is linked:

- Links to related records are generated and highlighted automatically, and respect security and access rules.
- Business views give SQL tools access to the data without writing joins. Most are generated from the dictionary.
- View every report on screen before printing it or saving it as Excel, HTML, XML, Word or PDF.

### Drill-down and drill-across

| | Does | Example |
| --- | --- | --- |
| Drill-down | Opens a new report for the selected entity, or the source transactions behind a total | From an order header to its lines, or from a monthly total to the transactions |
| Drill-across | Opens another report filtered on the selected entity | From a product line to the order lines or invoice lines that contain it |

### Types of reports

| Type | Based on | Use |
| --- | --- | --- |
| List reports | Any window. Several reports per window | Start from the window, or put them on the menu with parameters |
| Financial reports | Report views | Summarized information |
| OLAP views | Data for third party OLAP tools | Look at dimensions such as accounts, products or customers in tables or charts |

### Customizing reports

New views of the data can be created with your own SQL SELECT statement. You do not need to resolve foreign keys or handle data security, because iDempiere does both.

You can define these at System, Tenant, Organization or User level:

- columns and their order;
- sorting and grouping;
- column headings;
- sums, counts, minimum, maximum, mean, deviation and variance for numeric columns.

Reports use the language the user chose at login, so each user can have a different language. Select data with report parameters or with the query panel.

## Safe-fail transactions

Most applications are designed to be fail-safe: they assume everything works. When something fails, experts search for the cause later. iDempiere is designed to be safe-fail: every transaction can be repeated and regenerated. Most failures are found by the system. If recovery is not possible, the error is isolated and the rest of the system keeps working.

A counter sale, for example, is split into small transactions:

- Material transaction (adjust inventory), then material accounting for each accounting schema, then posting.
- Invoice transaction (calculate tax, create the invoice), then invoice accounting for each schema, then posting.
- Receipt transaction (create the receipt), then receipt accounting for each schema, then posting.

<div className="diagram">

![On commit, only the Material Transaction and the Invoice Transaction run, and the user continues. Material Accounting, Invoice Accounting, the Receipt Transaction and Receipt Accounting, each followed by posting, run later and asynchronously on the server.](/img/docs/business-overview/transaction-decoupling.svg)

</div>

Ten transactions instead of one or two may look like overkill, but it is faster and more reliable:

- On commit, only the material and invoice transactions run. The user can continue at once.
- The other transactions are scheduled, optionally batched, and run in parallel on the server. Load balancing keeps online response fast.
- Each transaction does one task, so a failure is isolated and easy to find.
- Transactions communicate by messages, so they can be batched.
- New functionality is easier to add.
- If the main transaction succeeds, the user keeps working. The others are generated after the problem is fixed.
- The system checks regularly that transactions are complete. If one is not, the administrator and the user get a notice.

## Help

- **Field help:** each field has context-sensitive help. Hover over the field label for a short text, or open the full help from the toolbar. The texts are stored in the Application Dictionary, and users with the right privilege can change them.
- **Online help:** opens a web site, for example your own procedures manual.
- **Support request:** creates an email to your support person or team, with details of the user's environment and the task in progress.
- **Trace level:** a user preference that sets how much is logged.

## Scalability

iDempiere scales because of:

- a wide choice of hardware and operating systems;
- PostgreSQL or Oracle as the database;
- several iDempiere servers in a cluster.

Posting is decoupled from data entry. Data that must be current at once is posted separately from less urgent work, such as matching a payment with an open invoice. Users do not post documents themselves: the server posts unposted transactions periodically, under the administrator's control.

## Related pages

- [Security](./security.md)
- [Performance Analysis](../processes/performance-analysis.md)
- [Technical overview](./technical-overview.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
