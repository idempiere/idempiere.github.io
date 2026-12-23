---
sidebar_position: 30
description: Reference of the CalloutOrder methods that fill order header and line fields while a user edits a Sales or Purchase Order.
tags: [development]
applies_to: "14"
last_reviewed: 2026-11-20
---
# Order callouts

This page lists the methods of `org.compiere.model.CalloutOrder` and the fields each one sets. Read it before you add your own callout to an order column, so you know which values core already changes. Applies to iDempiere 14.

<!-- gen:start id=callouts -->

## Callout methods

`CalloutOrder` is in the `org.adempiere.base.callout` bundle. The same methods serve Sales and Purchase Orders. The "Sets" column lists only fields the method writes with `mTab.setValue`. Several methods also write window context values, such as `EnforcePriceLimit` and `DiscountSchema`.

### Header methods

| Method | What it does | Sets |
| --- | --- | --- |
| `docType` | Applies the defaults of the selected document type and sets the document number sequence. | `C_PaymentTerm_ID`, `DeliveryRule`, `DeliveryViaRule`, `DocumentNo`, `FreightCostRule`, `InvoiceRule`, `IsDropShip`, `PaymentRule` |
| `bPartner` | Copies the Business Partner's defaults: price list, locations, contacts, payment and delivery rules, sales representative. | `AD_User_ID`, `Bill_BPartner_ID`, `Bill_Location_ID`, `Bill_User_ID`, `C_BPartner_Location_ID`, `C_PaymentTerm_ID`, `DeliveryRule`, `DeliveryViaRule`, `Description`, `FreightCostRule`, `InvoiceRule`, `IsDiscountPrinted`, `M_PriceList_ID`, `POReference`, `PaymentRule`, `SalesRep_ID` |
| `bPartnerBill` | Copies the defaults of the invoice Business Partner. | `Bill_Location_ID`, `Bill_User_ID`, `C_PaymentTerm_ID`, `Description`, `InvoiceRule`, `IsDiscountPrinted`, `M_PriceList_ID`, `POReference`, `PaymentRule` |
| `warehouse` | Adjusts the delivery rule when the warehouse changes. | `DeliveryRule` |
| `organization` | Sets the organization's default warehouse when no warehouse is set. Also used by `M_InOut`, `M_Inventory` and `M_Requisition`. | `M_Warehouse_ID` |
| `priceList` | Calls `priceListFill`: sets currency and tax-included flag, and puts the price list version and pricing flags in the window context. | `C_Currency_ID`, `IsTaxIncluded` |
| `priceListReadOnly` | Same as `priceList`, but only refreshes the window context. Used when navigating between records. | None |
| `paymentTerm` | Marks the payment schedule as valid or invalid. Deprecated since iDempiere 13 and marked for removal: the logic moved to `MOrder.beforeSave`. | `IsPayScheduleValid` |
| `SalesOrderTenderType` | Copies the post-dated flag and tender type from the POS tender type. Deprecated since iDempiere 13 and marked for removal. | `IsPostDated`, `TenderType` |

### Line methods

| Method | What it does | Sets |
| --- | --- | --- |
| `product` | Clears the charge and attribute set instance, then prices the product with `IProductPricing`. Calls `tax`. | `C_Charge_ID`, `C_Currency_ID`, `C_UOM_ID`, `Discount`, `M_AttributeSetInstance_ID`, `PriceActual`, `PriceEntered`, `PriceLimit`, `PriceList`, `QtyOrdered` |
| `charge` | Takes the price from the charge and sets list and limit price to zero. Calls `tax`. | `C_Charge_ID`, `C_UOM_ID`, `Discount`, `M_AttributeSetInstance_ID`, `PriceActual`, `PriceEntered`, `PriceLimit`, `PriceList`, `S_ResourceAssignment_ID` |
| `tax` | Finds the tax from the product or charge and the Business Partner location. Calls `amt`. | `C_Tax_ID` |
| `amt` | Recalculates discount or actual price, the line net amount, and enforces the price limit. | `Discount`, `LineNetAmt`, `PriceActual`, `PriceEntered`, `PriceLimit`, `PriceList` |
| `qty` | Keeps the entered quantity and the ordered quantity consistent with the unit of measure conversion. | `PriceEntered`, `QtyEntered`, `QtyOrdered` |
| `navigateOrderLine` | Refreshes the pricing context (price list version, price limit and discount schema flags) when the user moves to another line. | None |

The line methods call each other in a chain: `product` and `charge` call `tax`, and `tax` calls `amt`. A change to the product therefore also recalculates tax and amounts.

## How the methods are attached

The column a method runs on is configured in the Application Dictionary (`AD_Column.Callout`), not in the code. Check the column definitions in the Table and Column window before you rely on a method firing for a field. The Javadoc of `amt` and `qty` names the columns that call them: `QtyOrdered`, `Discount` and `PriceActual` for `amt`, and `C_UOM_ID`, `QtyEntered` and `QtyOrdered` for `qty`.

<!-- gen:end id=callouts -->

## Override or extend

To add behaviour, register your own column callout in a plug-in instead of changing `CalloutOrder`. See [Developing plug-in callouts](/docs/develop/plugins/plugin-callouts).

## Related pages

- [Sales Order lifecycle](./sales-order-lifecycle.md)
- [Order columns](./order-columns.md)
