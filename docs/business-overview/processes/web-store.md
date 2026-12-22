---
sidebar_position: 9
description: "Background on the original iDempiere Web Store design: the online catalog, online orders and supporting components. Deprecated."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Web Store

This page describes the design of the original Web Store, for background. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

:::warning

The Web Store is not available in iDempiere. Its menu entries are still in the menu, but they are deprecated.

:::

The Web Store gave an organization a web shop on the same data as the rest of the system, with no synchronization. Its pages used cascading style sheets, so the look could match an existing web site.

<div className="diagram">

![Customers browse the product hierarchy and catalogue or search it, add products to the shopping basket, sign in or sign up, confirm the order and enter payment information. The result is an order receipt or a payment denied page. Info Request and Counter are separate entry points.](/img/docs/business-overview/web-store.svg)

</div>

## Online catalog

- Visitors viewed and searched the catalog, with product images and specifications.
- Business Partner access rights limited which products a visitor saw. After sign-in, prices followed the customer's own pricing.
- Hierarchies limited the product selection. Visitors searched by Product Category or product attributes.

## Online orders

1. The customer added items to the shopping basket from the catalog or a web form, and could change or remove them.
2. Sign-in with secure access was required, to use the stored customer data.
3. The customer entered or confirmed the payment information. The card number was checked for typing errors before authorization, to avoid fees for rejected transactions.
4. After the payment was confirmed, the order was created and the receipt shown with the authorization code.
5. An email notified the person responsible for web orders.

## Supporting components

- **User management:** stored user data and cookies allowed automatic sign-in. Users confirmed their email address, to reduce fraud.
- **Counter:** web statistics on visitors and clicks.
- **Info requests:** a web request was sent to one or more email addresses, with an optional confirmation to the requester. It became a Request in CRM.

## Related pages

- [Customer Relationship Management](./customer-relationship-management.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
