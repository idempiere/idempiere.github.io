---
sidebar_position: 4
description: "How iDempiere structures information: System, Tenant and Organization levels, service centres, languages, dimensions and trees."
tags: [functional, architecture]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Information architecture

This page explains how iDempiere structures business information, and why you can change that structure while the system is in use. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

Many systems are built around a fixed "set of books". iDempiere keeps information at the level of the individual transaction, so you can add or change structures midstream.

## System, Tenant and Organization

Organizations can share data or keep it private, without copying it. Secure, structured sharing is what makes central functions, outsourcing and service centres possible.

<div className="diagram">

![Three levels: System at the top, Tenant A and Tenant B below it, and organizations with a hierarchy (Organization 1 with Org 1.1 and Org 1.2, and Organization 2) at the bottom. Lower levels can view and use data from higher levels.](/img/docs/business-overview/entity-levels.svg)

</div>

| Level | Holds |
| --- | --- |
| System | Infrastructure data. It can also hold Business Partners, Products and accounting schemas for the whole installation. One System is one database installation |
| Tenant | The information and accounting structure of one entity or group of entities, with its shared Business Partners, Products and similar data |
| Organization | The level where transactions happen. System and Tenant cannot hold transactions. Organizations can form a hierarchy, in which children can access their parent's data |

Who can change what:

- A user enters or changes data only at levels where the Role has write access.
- Data of higher levels can be viewed and used, but not changed. A System-level Role changes System data but does not see Tenant or Organization data. An Organization-level Role uses System and Tenant data but cannot change it.
- A Role can maintain several levels, for example one Tenant and one Organization.

Accounting information for entities such as Business Partners and Products is kept at Tenant and Organization level, not at System level. To use a shared System-level entity, an Organization enters or defaults its accounting information. Without it, the entity is not visible. Each Organization can choose what it takes over.

You can also reorganize the Organization structure or merge entities.

### Service centres and legal entities

- A service centre is a virtual Organization that works for other Organizations, for example central purchasing or outsourced accounting.
- Roles give a central department or an external partner access to just the functional area and data it needs. A service centre works across Organizations without changing Role, even when they have different information and accounting structures.
- Transactions that cross legal entities are accounted correctly in each entity. This can include cost charges, for example when the selling Organization is a different legal entity than the one owning the product.

## Languages

You can translate:

- windows;
- reports;
- messages;
- seed data, such as status values like Open and Closed;
- transactions.

Each user chooses a language. Documents for a customer or vendor are printed in the partner's language, with the address and date formats of the destination country. Because translation is based on the Application Dictionary, all elements are translated the same way.

## Changing the structure midstream

During an implementation, or years later, users often find that some information is not needed, or that new information is. iDempiere lets you add, change or delete information dimensions at any time. The structures used for analysis are kept up to date automatically.

## Dimensions and trees

Predefined dimensions:

| Dimension | Includes |
| --- | --- |
| Organization | Owning Organization (balance sheet), transacting Organization or service centre |
| Account | Natural account |
| Date and time | Transaction date, accounting date |
| Product | Product, Product Category |
| Business Partner | Business Partner, Business Partner Category |
| Project | Project |
| Marketing | Channel, Campaign |
| Location | From and to, for warehouses and Business Partners |
| Activity | For activity-based costing |

You can define more dimensions, validated by lists or table lookups.

Every dimension can have trees. A tree adds summary levels, for example the Organization structure, or the positions of the balance sheet and income statement. Trees can change at any time, and the change applies at once.

Each dimension has a primary tree and can have more summary trees. Use them to compare an old and a new structure, or for parallel hierarchies, such as Business Partners by industry and by category (wholesale, retail, consumer).

Trees also avoid double entry. If divisions are made of branches, you enter the branch, and the division follows from the tree.

## Less data entry

iDempiere derives information from the context of the transaction, so users enter as few fields as possible. Information collected at the source is available to every process, for example order entry captures what CRM needs. If a piece of information is not needed, the user is not asked for it.

## Combining dimensions

Report on any combination of dimensions, for example results by Business Partner and region, or by product group and period. Every transaction keeps the source and accounting currency, the unit of measure and the quantity.

## Related pages

- [Currencies, accounting and costing](./currencies-accounting-costing.md)
- [Security](./security.md)
- [Tenant](../../basic-functional/vocabulary.md#tenant) and [Organization](../../basic-functional/vocabulary.md#organization) in the Vocabulary

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
