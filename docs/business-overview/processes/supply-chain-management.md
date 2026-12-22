---
sidebar_position: 6
description: "How iDempiere manages products, price lists, warehouses with bin locations, stock counts and replenishment."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Supply Chain Management

Supply Chain Management covers all material management: receipts, shipments, movements and counts, within a Tenant and its Organizations, and to and from suppliers and customers. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

<div className="diagram">

![The Warehouse is at the centre. Material Receipts bring goods in and Customer Shipments take them out. Inventory Move, Physical Inventory and Production change stock. Valuation and costing, available to promise and replenishment are calculated from warehouse data.](/img/docs/business-overview/supply-chain-management.svg)

</div>

## Product catalog

- The catalog lists Products and Services, with optional Bills of Material and substitutes.
- Products are organized in categories and hierarchies.
- Search across products by attributes, for example "all yellow shirts with short sleeves".
- Import and update purchase prices from vendors.

## Price lists

- Multiple price lists for everything you buy and sell.
- Purchase price lists control supplier discounts.
- General and customer-specific sales price lists.
- Price lists are valid by date, for special sales campaigns.

## Warehouses

- Several warehouses, each with storage locations (Bin Locations) for shelves and bays.
- Split a physical warehouse into logical ones, such as receiving, quality assurance, bulk storage and picking.
- Set priorities so that picking follows a fixed sequence of locations.
- Move stock between locations and warehouses. Moves between warehouses can produce shipping documents and manage stock in transit.

## Stock counts

A stock count records the difference between the book quantity and the counted quantity, and posts the difference. Sales continue while the count is entered.

Stock used internally can be written off. This records the stock decrease and its accounting.

## Materials management

- Create shipment documents in batches or per order.
- Compare goods received with the Purchase Order or the vendor invoice.
- See the quantity available to promise, after reservations for customer orders and expected vendor receipts.
- Create replenishment lists from replenishment rules, and generate requisitions or Purchase Orders from them.

## Related pages

- [Quote to Cash](./quote-to-cash.md)
- [Requisition to Pay](./requisition-to-pay.md)
- [Product](../../basic-functional/vocabulary.md#product) in the Vocabulary

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
