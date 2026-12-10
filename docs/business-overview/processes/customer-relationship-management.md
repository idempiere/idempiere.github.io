---
sidebar_position: 4
description: "How iDempiere handles customer relationships: Requests, marketing campaigns, profitability analysis and online self-service."
tags: [functional]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Customer Relationship Management

Customer Relationship Management (CRM) in iDempiere is not a separate module. It is a view of all activities with customers and prospects, on the same data as the rest of the system. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

Because CRM is part of the business process, there is no batch job or synchronization with the back office.

<div className="diagram">

![Requests are created from web requests, email, leads, marketing campaigns and account status alerts. A Request keeps a history and can create an email confirmation, an Offer, a Sales Order or a Vendor Invoice. On the web, customers and vendors check request status, see open orders, invoices and payments, and enter requests and payment information.](/img/docs/business-overview/crm.svg)

</div>

## Requests

A Request tracks a lead, a question or an activity. iDempiere supports these types:

| Type | Used for |
| --- | --- |
| Information | Structured or unstructured requests from the web or email |
| Service | A service at a given time and place |
| Charge | Reimbursement of costs |
| Account | A customer or vendor order, shipment, invoice or payment |
| Warranty | A product or service issue |
| Help | Structured or unstructured customer service requests |

What you can do with a Request:

- convert it into a target document, such as an offer, an order or an invoice, depending on its type;
- send a confirmation email with a tracking number, by hand or automatically;
- assign it to a user for action or follow-up, with escalation and closure according to a defined process and timescale.

The person who created the Request can update it using the tracking number. Requests can also be created from the account status, for example the date of the last sale or an overdue payment.

## Marketing campaigns

- Create mailings, or Requests for the sales team to follow up. Select customers by last sale, sales volume, products bought or other criteria.
- Import prospect addresses for mailings or follow-up.
- Link each document, such as an order or invoice, to its campaign, then report the revenue and gross profit per campaign.

## Customer profitability

Report revenue and gross profit per customer or customer group over a period, with the built-in reporting or with third party report writers and OLAP viewers.

## Self-service

Authorized Business Partner contacts (customers, vendors or employees) can use a web browser to:

- see their account balance, invoices and similar information;
- start follow-ups and pay open items;
- register for marketing material on chosen topics;
- download files, such as material safety data sheets.

## Related pages

- [Partner Management](./partner-management.md)
- [Business Partner](../../basic-functional/business-partner.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
