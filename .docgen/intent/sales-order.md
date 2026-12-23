# Intent notes: Sales Order (human-written, never generated)

Fill in what the code cannot tell the expert. The pilot ran with only the notes below.

- Audience priority: plug-in developers first, implementers second.
- Sales and purchase orders share `MOrder`. Pages in the sales section describe the sales side and mention purchase-side differences only where the same method branches.
- Checked against `MOrder`, `DocumentEngine`, `Doc_Order` and `CalloutOrder` on 2026-12-23. Keep these facts when the pages are regenerated:
  - Reverse - Correct ends in Reversed (`RE`), which `DocumentEngine.reverseCorrectIt` sets. It is not Voided.
  - A validator error sets Invalid only in Prepare and Complete. For the other actions the method returns `false` and the status stays.
  - `reverseCorrectIt` fires its before and after timing before it calls `voidIt`.
  - The sales commitment release uses `QtyOrdered.max(shipped quantity)`, not the shipped quantity.
  - Only `CalloutOrder.paymentTerm` is deprecated. `SalesOrderTenderType` is not.
- TODO (human): which document subtypes are actually used in typical installations, and which are legacy.
- TODO (human): known pitfalls in production (for example re-activating orders with shipments).
