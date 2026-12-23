---
sidebar_position: 20
description: Reference of the C_Order and C_OrderLine columns with their Application Dictionary names, data types and descriptions.
tags: [development]
applies_to: "14"
last_reviewed: 2026-12-23
---
# Order columns

This page lists the columns of the order header table `C_Order` and the order line table `C_OrderLine`, as defined in the Application Dictionary. Use it to find the technical name behind a field when you write SQL, a model validator or a report. Applies to iDempiere 14.

The tables below are generated from the `I_C_Order` and `I_C_OrderLine` interfaces, which the model generator writes from the Application Dictionary. Do not edit them by hand. Regenerate them instead.

<!-- gen:start id=columns -->

## `C_Order` columns

Source: `org.adempiere.base/src/org/compiere/model/I_C_Order.java` (93 columns, standard audit columns not listed).

| Column | Name | Type | Description |
| --- | --- | --- | --- |
| `AD_OrgTrx_ID` | Trx Organization | ID | Performing or initiating organization |
| `AD_User_ID` | User/Contact | ID | User within the system - Internal or Business Partner Contact |
| `AmountRefunded` | Amount Refunded | Number |   |
| `AmountTendered` | Amount Tendered | Number |   |
| `Bill_BPartner_ID` | Invoice Partner | ID | Business Partner to be invoiced |
| `Bill_Location_ID` | Invoice Location | ID | Business Partner Location for invoicing |
| `Bill_User_ID` | Invoice Contact | ID | Business Partner Contact for invoicing |
| `C_Activity_ID` | Activity | ID | Business Activity |
| `C_BPartner_ID` | Business Partner | ID | Identifies a Business Partner |
| `C_BPartner_Location_ID` | Partner Location | ID | Identifies the (ship to) address for this Business Partner |
| `C_Campaign_ID` | Campaign | ID | Marketing Campaign |
| `C_CashLine_ID` | Cash Journal Line | ID | Cash Journal Line |
| `C_CashPlanLine_ID` | Cash Plan Line | ID |   |
| `C_Charge_ID` | Charge | ID | Additional document charges |
| `C_ConversionType_ID` | Currency Type | ID | Currency Conversion Rate Type |
| `C_CostCenter_ID` | Cost Center | ID |   |
| `C_Currency_ID` | Currency | ID | The Currency for this record |
| `C_Department_ID` | Department | ID |   |
| `C_DocType_ID` | Document Type | ID | Document type or rules |
| `C_DocTypeTarget_ID` | Target Document Type | ID | Target document type for conversing documents |
| `C_Opportunity_ID` | Sales Opportunity | ID |   |
| `C_Order_ID` | Order | ID | Order |
| `C_Order_UU` | C_Order_UU | UUID |   |
| `C_OrderSource_ID` | Order Source | ID |   |
| `C_Payment_ID` | Payment | ID | Payment identifier |
| `C_PaymentTerm_ID` | Payment Term | ID | The terms of Payment (timing, discount) |
| `C_POS_ID` | POS Terminal | ID | Point of Sales Terminal |
| `C_Project_ID` | Project | ID | Financial Project |
| `ChargeAmt` | Charge amount | Number | Charge Amount |
| `CopyFrom` | Copy From | String | Copy From Record |
| `DateAcct` | Account Date | Date | Accounting Date |
| `DateOrdered` | Date Ordered | Date | Date of Order |
| `DatePrinted` | Date Printed | Date | Date the document was printed. |
| `DatePromised` | Date Promised | Date | Date Order was promised |
| `DeliveryRule` | Delivery Rule | String | Defines the timing of Delivery |
| `DeliveryViaRule` | Delivery Via | String | How the order will be delivered |
| `Description` | Description | String | Optional short description of the record |
| `DocAction` | Document Action | String | The targeted status of the document |
| `DocStatus` | Document Status | String | The current status of the document |
| `DocumentNo` | Document No | String | Document sequence number of the document |
| `DropShip_BPartner_ID` | Drop Ship Business Partner | ID | Business Partner to ship to |
| `DropShip_Location_ID` | Drop Shipment Location | ID | Business Partner Location for shipping to |
| `DropShip_User_ID` | Drop Shipment Contact | ID | Business Partner Contact for drop shipment |
| `FreightAmt` | Freight Amount | Number | Freight Amount |
| `FreightCostRule` | Freight Cost Rule | String | Method for charging Freight |
| `GrandTotal` | Grand Total | Number | Total amount of document |
| `InvoiceRule` | Invoice Rule | String | Frequency and method of invoicing |
| `IsApproved` | Approved | Yes/No | Indicates if this document requires approval |
| `IsCreditApproved` | Credit Approved | Yes/No | Credit has been approved |
| `IsDelivered` | Delivered | Yes/No |   |
| `IsDiscountPrinted` | Discount Printed | Yes/No | Print Discount on Invoice and Order |
| `IsDropShip` | Drop Shipment | Yes/No | Drop Shipments are sent directly to the Drop Shipment Location |
| `IsInvoiced` | Invoiced | Yes/No | Is this invoiced? |
| `IsPayScheduleValid` | Pay Schedule valid | Yes/No | Is the Payment Schedule is valid |
| `IsPrinted` | Printed | Yes/No | Indicates if this document / line is printed |
| `IsPriviledgedRate` | Privileged Rate | Yes/No |   |
| `IsSelected` | Selected | Yes/No |   |
| `IsSelfService` | Self-Service | Yes/No | This is a Self-Service entry or this entry can be changed via Self-Service |
| `IsSOTrx` | Sales Transaction | Yes/No | This is a Sales Transaction |
| `IsTaxIncluded` | Price includes Tax | Yes/No | Tax is included in the price |
| `IsTransferred` | Transferred | Yes/No | Transferred to General Ledger (i.e. accounted) |
| `Link_Order_ID` | Linked Order | ID | This field links a sales order to the purchase order that is generated from it. |
| `M_FreightCategory_ID` | Freight Category | ID | Category of the Freight |
| `M_PriceList_ID` | Price List | ID | Unique identifier of a Price List |
| `M_Shipper_ID` | Shipper | ID | Method or manner of product delivery |
| `M_Warehouse_ID` | Warehouse | ID | Storage Warehouse and Service Point |
| `Pay_BPartner_ID` | Payment BPartner | ID | Business Partner responsible for the payment |
| `Pay_Location_ID` | Payment Location | ID | Location of the Business Partner responsible for the payment |
| `PaymentRule` | Payment Rule | String | How you pay the invoice |
| `POReference` | Order Reference | String | Transaction Reference Number (Sales Order, Purchase Order) of your Business Partner |
| `Posted` | Posted | Yes/No | Posting status |
| `PriorityRule` | Priority | String | Priority of a document |
| `Processed` | Processed | Yes/No | The document has been processed |
| `ProcessedOn` | Processed On | Number | The date+time (expressed in decimal format) when the document has been processed |
| `Processing` | Process Now | Yes/No |   |
| `PromotionCode` | Promotion Code | String | User entered promotion code at sales time |
| `QuotationOrder_ID` | Quotation | ID | Quotation used for generating this order |
| `Ref_Order_ID` | Referenced Order | ID | Reference to corresponding Sales/Purchase Order |
| `SalesRep_ID` | Sales Representative | ID | Sales Representative or Company Agent |
| `SendEMail` | Send EMail | Yes/No | Enable sending Document EMail |
| `ShippingRateInquiry` | Rate Inquiry | String |   |
| `TotalLines` | Total Lines | Number | Total of all document lines |
| `User1_ID` | User Element List 1 | ID | User defined list element #1 |
| `User2_ID` | User Element List 2 | ID | User defined list element #2 |
| `Volume` | Volume | Number | Volume of a product |
| `Weight` | Weight | Number | Weight of a product |

## `C_OrderLine` columns

Source: `org.adempiere.base/src/org/compiere/model/I_C_OrderLine.java` (60 columns, standard audit columns not listed).

| Column | Name | Type | Description |
| --- | --- | --- | --- |
| `AD_OrgTrx_ID` | Trx Organization | ID | Performing or initiating organization |
| `C_Activity_ID` | Activity | ID | Business Activity |
| `C_BPartner_ID` | Business Partner | ID | Identifies a Business Partner |
| `C_BPartner_Location_ID` | Partner Location | ID | Identifies the (ship to) address for this Business Partner |
| `C_Campaign_ID` | Campaign | ID | Marketing Campaign |
| `C_Charge_ID` | Charge | ID | Additional document charges |
| `C_CostCenter_ID` | Cost Center | ID |   |
| `C_Currency_ID` | Currency | ID | The Currency for this record |
| `C_Department_ID` | Department | ID |   |
| `C_Order_ID` | Order | ID | Order |
| `C_OrderLine_ID` | Sales Order Line | ID | Sales Order Line |
| `C_OrderLine_UU` | C_OrderLine_UU | UUID |   |
| `C_Project_ID` | Project | ID | Financial Project |
| `C_ProjectPhase_ID` | Project Phase | ID | Phase of a Project |
| `C_ProjectTask_ID` | Project Task | ID | Actual Project Task in a Phase |
| `C_Tax_ID` | Tax | ID | Tax identifier |
| `C_UOM_ID` | UOM | ID | Unit of Measure |
| `CreateProduction` | Create Production | String |   |
| `CreateShipment` | Create Shipment | String |   |
| `DateDelivered` | Date Delivered | Date | Date when the product was delivered |
| `DateInvoiced` | Date Invoiced | Date | Date printed on Invoice |
| `DateOrdered` | Date Ordered | Date | Date of Order |
| `DatePromised` | Date Promised | Date | Date Order was promised |
| `Description` | Description | String | Optional short description of the record |
| `Discount` | Discount % | Number | Discount in percent |
| `FreightAmt` | Freight Amount | Number | Freight Amount |
| `IsDescription` | Description Only | Yes/No | if true, the line is just description and no transaction |
| `Line` | Line No | Integer | Unique line for this document |
| `LineNetAmt` | Line Amount | Number | Line Extended Amount (Quantity * Actual Price) without Freight and Charges |
| `Link_OrderLine_ID` | Linked Order Line | ID | This field links a sales order line to the purchase order line that is generated from it. |
| `M_AttributeSetInstance_ID` | Attribute Set Instance | ID | Product Attribute Set Instance |
| `M_Product_ID` | Product | ID | Product, Service, Item |
| `M_Shipper_ID` | Shipper | ID | Method or manner of product delivery |
| `M_Warehouse_ID` | Warehouse | ID | Storage Warehouse and Service Point |
| `PP_Cost_Collector_ID` | Manufacturing Cost Collector | ID |   |
| `PriceActual` | Unit Price | Number | Actual Price |
| `PriceCost` | Cost Price | Number | Price per Unit of Measure including all indirect costs (Freight, etc.) |
| `PriceEntered` | Price | Number | Price Entered - the price based on the selected/base UoM |
| `PriceLimit` | Limit Price | Number | Lowest price for a product |
| `PriceList` | List Price | Number | List Price |
| `Processed` | Processed | Yes/No | The document has been processed |
| `QtyDelivered` | Delivered Quantity | Number | Delivered Quantity |
| `QtyEntered` | Quantity | Number | The Quantity Entered is based on the selected UoM |
| `QtyInvoiced` | Quantity Invoiced | Number | Invoiced Quantity |
| `QtyLostSales` | Lost Sales Qty | Number | Quantity of potential sales |
| `QtyOrdered` | Ordered Quantity | Number | Ordered Quantity |
| `QtyReserved` | Reserved Quantity | Number | Reserved Quantity |
| `Ref_OrderLine_ID` | Referenced Order Line | ID | Reference to corresponding Sales/Purchase Order |
| `RRAmt` | Revenue Recognition Amt | Number | Revenue Recognition Amount |
| `RRStartDate` | Revenue Recognition Start | Date | Revenue Recognition Start Date |
| `S_ResourceAssignment_ID` | Resource Assignment | ID | Resource Assignment |
| `User1_ID` | User Element List 1 | ID | User defined list element #1 |
| `User2_ID` | User Element List 2 | ID | User defined list element #2 |

<!-- gen:end id=columns -->

## Related pages

- [Sales Order lifecycle](./sales-order-lifecycle.md)
- [Order callouts](./order-callouts.md)
