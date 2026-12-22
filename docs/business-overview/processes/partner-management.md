---
sidebar_position: 5
description: "How iDempiere links Tenants for lead distribution, shared services, centrally maintained data and automatic counter documents."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Partner Management

Partner Management links Tenants to each other, for organizations that work with partners, franchisees or associated companies. It covers lead distribution, service requests, marketing expenses and shared services. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

<div className="diagram">

![Two servers exchange Requests. Partners that are not connected use a web interface on each server. Central services work with both servers, and both servers share central information.](/img/docs/business-overview/partner-management.svg)

</div>

## Relationship management across servers

Partner Management provides CRM across Tenants. Requests are exchanged automatically with connected partners. Partners that are not connected use a web interface.

- **Leads:** create leads, distribute them to Business Partners, and follow their progress and results.
- **Marketing expenses:** partners create charge invoices for marketing expenses directly in your system.
- **Service and warranty requests:** start, follow up and manage them.

## Shared services

A service provider can deliver services such as accounting, help desk or shipping to associated Business Partners, for example franchisees. The provider sees only the information needed for the task, across several Tenants and Organizations.

## Centrally maintained data

Maintain data such as Products, Price Lists or accounting information centrally for all partners. Partners can add their own entries, but cannot change the central ones. This suits a network of organizations, such as a franchise.

## Counter documents

When two related but independent organizations trade with each other, iDempiere can create the matching document in the other organization automatically:

1. A franchisee, a separate legal entity, places a Purchase Order with the franchisor.
2. The matching Sales Order is created in the franchisor's ledger.
3. When the franchisor ships, a Material Receipt is created in the franchisee's ledger.
4. The same happens for each transaction set up for counter documents.

This handles GST correctly between the legal entities, lets each side record its own product costs, and saves data entry.

The franchisee can also confirm the receipt of the goods. This manages goods in transit, and the franchisor raises no invoice until the receipt is confirmed.

## Related pages

- [Customer Relationship Management](./customer-relationship-management.md)
- [Information architecture](../architecture/information-architecture.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
