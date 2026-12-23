---
sidebar_position: 10
description: How a Sales Order moves through its document statuses in MOrder, what each action changes, and where plug-ins can hook in.
tags: [development, functional]
applies_to: "14"
last_reviewed: 2026-12-23
---
# Sales Order lifecycle

This page explains how the `MOrder` model class processes a Sales Order: the checks it runs, the records it creates and the points where a plug-in can step in. It is for plug-in developers and implementers who need to predict what a document action does. Applies to iDempiere 14.

<!-- gen:start id=lifecycle -->

## How it works

A Sales Order is a row in `C_Order` with `IsSOTrx='Y'`. `MOrder` implements `DocAction`, so the document engine calls one method per document action. Purchase orders use the same class. This page notes their differences only where the same method branches.

| Document action | Method | Resulting status | Main effect |
| --- | --- | --- | --- |
| Prepare (`PR`) | `prepareIt` | In Progress (`IP`) or Invalid (`IN`) | Validates the order, reserves stock, calculates tax and the payment schedule |
| Complete (`CO`) | `completeIt` | Completed (`CO`), Waiting Payment (`WP`) or Invalid (`IN`) | Finalizes the order and, depending on the subtype, creates the shipment and invoice |
| Void (`VO`) | `voidIt` | Voided (`VO`) | Sets line quantities to zero, reverses generated documents, releases reservations |
| Close (`CL`) | `closeIt` | Closed (`CL`) | Reduces ordered quantity to the delivered quantity and records the rest as lost sales |
| Reverse - Correct (`RC`) | `reverseCorrectIt` | Reversed (`RE`) | Runs the same logic as Void |
| Reverse - Accrual (`RA`) | `reverseAccrualIt` | No change | Not supported for orders. The method always returns `false` |
| Re-activate (`RE`) | `reActivateIt` | In Progress (`IP`) | Reopens the order for editing and deletes its accounting facts |

## Prepare

`prepareIt` returns Invalid (`IN`) at the first failed check and sets the process message. The checks run in this order:

1. The accounting period for `DateAcct` must be open.
2. If the delivery via rule is Shipper, a shipper must be set, and the freight charge is calculated.
3. The order must have at least one line.
4. With the delivery rule Complete Order, no product may be excluded from automatic delivery, and each line's promised date must equal the header's.
5. The target document type replaces the current one. After the order has left Drafted, In Progress or Invalid, the type can only change when the target type is an offer (Quotation or Proposal). A Standard Order cannot change to another subtype if lines use a different warehouse than the header.
6. Products that require an attribute set instance must have one on the line.
7. Bill of materials products are exploded into their components (`explodeBOM`).
8. Stock is reserved for binding subtypes (`reserveStock`). A Proposal reserves nothing. This step is skipped when Complete will create the shipment immediately and no reservation exists yet.
9. Volume, weight and taxes are calculated (`calculateTaxTotal`).
10. A payment schedule is created for payment rule On Credit or Direct Debit when the grand total is not zero. In all other cases an existing payment schedule makes the order Invalid.
11. The credit manager checks the Business Partner's credit status (`Core.getCreditManager`).

## Complete

`completeIt` first handles three special cases:

- If the document action is Prepare, the order stays In Progress (`IP`).
- Quotation and Proposal subtypes are completed without creating any document. A Quotation also reserves stock.
- A Prepay Order without a payment or cash line goes to Waiting Payment (`WP`).

Otherwise it runs `prepareIt` again if needed, approves the order implicitly, and then:

1. Creates a counter document if the organization has one configured (`createCounterDoc`).
2. Creates the shipment for On Credit, Warehouse and POS orders, and for Prepay orders whose document type has auto-generate shipment enabled. If the warehouse allows negative inventory, the delivery rule is forced first.
3. Creates the invoice for POS and On Credit orders, and for Prepay orders whose document type has auto-generate invoice enabled.
4. Creates POS payments when the payment rule is Mixed POS Payment.
5. Sets the document action to Close and returns Completed (`CO`).

For purchase orders, Complete also distributes landed costs.

## Document subtypes

The subtype of the target document type decides what Complete creates. The codes are the values of `C_DocType.DocSubTypeSO`.

| Code | Subtype | Reserves stock | Complete creates |
| --- | --- | --- | --- |
| `SO` | Standard Order | Yes | Nothing. Shipments and invoices come from later processes |
| `OB` | Quotation | Yes, binding | Nothing |
| `ON` | Proposal | No | Nothing |
| `PR` | Prepay Order | Yes | Waits for payment. Shipment and invoice only if the document type enables them |
| `WI` | On Credit Order | Skipped when completed directly | Shipment and invoice |
| `WP` | Warehouse Order | Skipped when completed directly | Shipment |
| `WR` | POS Order | Skipped when completed directly | Shipment, invoice and, with Mixed POS Payment, payments |
| `RM` | Return Material | Yes | Nothing. `MOrder` has no branch for this subtype. Returns are processed with the `M_RMA` document (`MRMA`) |

## Void, close and re-activate

**Void** reverses every shipment and invoice of the order that is not already closed, reversed or voided (`createReversals`): completed ones are reversed, the others voided. Purchase orders use `createPOReversals` instead. Void then sets each line's ordered quantity and net amount to zero with a note in the description, recalculates taxes, releases reservations, unlinks requisitions, and deletes the order's accounting facts.

**Close** fails while a shipment for the order is In Progress. Otherwise it sets each line's ordered quantity to the delivered quantity, records the difference as lost sales, and releases the remaining reservations.

**Re-activate** requires an open period and a document type that allows re-activation (`DocumentEngine.canReactivateThisDocType`). For On Credit, Warehouse and POS orders it reverses the order's shipments and invoices with the same logic as Void. For other subtypes the existing shipments and invoices stay unchanged. In all cases it deletes the order's accounting facts and sets the document action back to Complete.

## Plug-in hook points

Each method calls `ModelValidationEngine.fireDocValidate` with a before and an after timing. A model validator or event handler that returns an error message stops the action. Prepare and Complete then set the status to Invalid (`IN`). The other actions fail, and the order keeps its status.

| Timing | Fired in |
| --- | --- |
| `TIMING_BEFORE_PREPARE`, `TIMING_AFTER_PREPARE` | `prepareIt` |
| `TIMING_BEFORE_COMPLETE`, `TIMING_AFTER_COMPLETE` | `completeIt` |
| `TIMING_BEFORE_VOID`, `TIMING_AFTER_VOID` | `voidIt` |
| `TIMING_BEFORE_CLOSE`, `TIMING_AFTER_CLOSE` | `closeIt` |
| `TIMING_BEFORE_REVERSECORRECT`, `TIMING_AFTER_REVERSECORRECT` | `reverseCorrectIt` |
| `TIMING_BEFORE_REVERSEACCRUAL`, `TIMING_AFTER_REVERSEACCRUAL` | `reverseAccrualIt` |
| `TIMING_BEFORE_REACTIVATE`, `TIMING_AFTER_REACTIVATE` | `reActivateIt` |

`reverseCorrectIt` fires both of its timings before it calls `voidIt`. To react after the order is reversed, use `TIMING_AFTER_VOID`.

`TIMING_AFTER_COMPLETE` fires after the shipment and invoice exist, so a validator can read them. An error there still marks the order Invalid.

<!-- gen:end id=lifecycle -->

## Related pages

- [Order columns](./order-columns.md)
- [Order callouts](./order-callouts.md)
- [Sales Order accounting](./sales-order-accounting.md)
- [Developing plug-in model validators](/docs/develop/plugins/plugin-modelvalidator)
- [Developing plug-in event handlers](/docs/develop/plugins/plugin-eventhandler)
