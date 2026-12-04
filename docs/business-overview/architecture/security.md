---
sidebar_position: 3
description: "How iDempiere controls access: login with a Role, Role controls, data access rules for tables, columns and records, and personal locks."
tags: [functional, architecture]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Security

This page explains how iDempiere decides what a user can see and do: Roles, Role controls, data access rules and personal locks. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

Function security is based on Roles, which control access to windows, reports and processes. Data security for Tenant and Organization data applies to every query.

Users log in with a user name, password, Role and optionally their language. Passwords are stored in encrypted form. See [Login](../../basic-functional/login.md).

<!-- TODO: verify — how iDempiere 14 enforces data security and stores passwords (hashed or encrypted). -->

## Roles

A user can have several Roles, but works with the one chosen at login. The Role defines:

- the Organizations, windows, processes, forms, workflows and tasks the user can access. Menu entries without access are hidden;
- what the user can do in them, through the Role controls below.

## Role controls

| Setting | Controls |
| --- | --- |
| Show Accounting | Access to the accounting tabs, which change the accounts a document posts to. Also the Posted button, to post at once instead of in the background, and the Account Info window |
| Can Report | Running reports |
| Can Export | Exporting data. Needs Can Report |
| Personal Lock | Locking records so that other Roles cannot access them |
| Personal Access | Access to locked records, whoever locked them |
| Read Only | Whether the Role can update records |
| Dependent Entities | Whether access rules also apply to screens and processes that use the record, for example orders and invoices that use a restricted Payment Term |
| Overwrite Price Limit | Overriding price limits on orders and invoices |
| Maintain Change Log | Keeping a log of changes made by users of this Role |
| Access all Orgs | Access to all Organizations. If off, access is limited to the Organizations assigned to the user |
| Preference Level | Whether users can set preferences at Tenant, Organization, window or user level |

<!-- TODO: verify — check the field names against the Role window in iDempiere 14. -->

## Data access rules

Role data access refines security for specific tables, columns or records. For example:

- some users can create Sales Orders only with the Payment Term "Immediate", not with credit terms;
- some users cannot use, or see the balance of, certain accounts in GL Journals.

## Personal lock

If the Role has Personal Lock, a padlock appears on the toolbar:

- **Open:** all users can access the record.
- **Closed:** only the user who locked it, and Roles with Personal Access, can access it.

## Related pages

- [Role](../../basic-functional/vocabulary.md#role) in the Vocabulary
- [Information architecture](./information-architecture.md), for Tenant and Organization levels

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
