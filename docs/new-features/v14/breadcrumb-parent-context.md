---
sidebar_label: Breadcrumb Parent Context
sidebar_position: 6
description: Automatically display parent record summaries and a detail popover in the ADWindow breadcrumb when working on subtabs.
tags:
  - user-experience
applies_to: ">=14"
last_reviewed: 2026-12-07
---

# Automatic parent record context in breadcrumb

**Goal:** User Experience  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7245](https://idempiere.atlassian.net/browse/IDEMPIERE-7245)
**Version:** iDempiere 14

## The problem

When you navigate from a header tab (such as Sales Order) into a subtab (such as Order Line), iDempiere hides the parent tab panel and displays only tab names in the breadcrumb bar (`Order > Order Line`). Important header information such as the document number, Business Partner, date, total amount, and document status is no longer visible while editing detail rows.

Quick Info (`AD_StatusLine`) in the right sidebar can show parent details, but it requires manual configuration for each window and disappears whenever you collapse the sidebar or work on a narrow screen.

## What changed

`ADWindow` now surfaces parent record context automatically in the breadcrumb bar for every window, with no Application Dictionary or database configuration required.

### Inline parent summary

Each ancestor link in the breadcrumb bar displays a concise record summary beside the tab name, for example `Order (80000 - Joe Block) > Order Line`.

- **All parent tab levels** use their table's `IsIdentifier` columns (`MTable.getIdentifierColumns()`), falling back to `DocumentNo`, `Value`, and `Name`.
- Long summaries are truncated with an ellipsis (`40` characters by default) and constrained with CSS (`max-width`) so the record navigation toolbar stays intact on desktop and mobile screens.

### Detail popover

Each ancestor link provides a read-only popover card showing key fields from that parent record:

- **Desktop hover:** Pointing at a parent breadcrumb link opens the popover after a `400` ms delay. Moving the pointer into the popover keeps it open, and moving away closes it after `350` ms.
- **Click or tap icon:** A small info icon next to each parent link toggles the popover immediately on click or tap, which also works on mobile devices. A click-opened popover stays open until you click outside, press Escape, click the icon again, or switch tabs.
- **Parent navigation preserved:** Clicking the parent breadcrumb link itself always navigates back to that parent tab and closes any open popover.

The popover builds its content on demand from the live parent `GridTab`:

1. It collects up to `12` deduplicated, displayed, non-empty fields in priority order: `IsIdentifier` columns first, then `IsSelectionColumn` fields (ordered by `SeqNoSelection`), then `IsDisplayedGrid` fields (ordered by `SeqNoGrid`, falling back to `IsDisplayed` fields if empty) to fill the remaining slots.
2. It excludes hidden, encrypted, obscured, button, heading, HTML, binary, image, chart, dashboard, selection grid, JSON, `AD_Client_ID`, and non-identifier primary key fields.
3. It formats lookup values, multi-select fields, dates, numbers, and `YesNo` fields automatically.
4. If the parent tab defines a Status Line (`AD_StatusLine`), the sanitized status line appears in the popover footer.

### Live refresh

When you save, delete, or refresh records on a subtab and iDempiere refreshes parent tabs (`refreshParentTabs()`), the breadcrumb updates inline parent summaries in place (for example, an updated `GrandTotal` on a Sales Order). Plain row navigation within a subtab triggers no extra database queries.

## How to use it

No setup is needed. The feature works automatically across all standard and custom windows.

1. Open the Sales Order window and select an existing Sales Order record.
2. Navigate into the Sales Order window => Order Line subtab.
3. Confirm that the breadcrumb shows the parent order summary inline beside the `Order` link and an info icon next to it.
4. Hover over the `Order` link on desktop, or click the info icon on desktop or mobile, to inspect key header fields in the popover card.
5. Edit an Order Line quantity or price and save to see the parent summary update in the breadcrumb.
6. Click the `Order` breadcrumb link to return to the header tab.

<!-- TODO: screenshot of Sales Order => Order Line showing the inline parent summary in the breadcrumb -->
![Breadcrumb inline parent summary](/img/docs/new-features/breadcrumb_parent_context.png)

![Breadcrumb parent detail popup](/img/docs/new-features/breadcrumb_parent_context_popup.png)

## Technical notes

- `org.adempiere.webui.adwindow.BreadCrumbParentContextHelper` provides static helpers (`hasRecordContext`, `getInlineSummary`, `getPopoverFields`, `getParentStatusLine`, and the `FieldEntry` record) to extract and format parent context from a `GridTab` without requiring a ZK desktop.
- `BreadCrumb.addPath(String label, String id, boolean clickable, GridTab gridTab)` overloads `addPath(String, String, boolean)` so existing callers keep working without changes.
- `BreadCrumb.refreshParentContext()` updates inline summary labels and info icon visibility in place from live ancestor `GridTab` data.
- `BreadCrumbLink` remains a direct child of the breadcrumb path layout with unchanged component IDs (`breadcrumb-<id>-<label>`), preserving `getParentLinks()`, `hasParentLink()`, and `AbstractADWindowContent.onParentRecord()`.
- Theme styles are defined in `org.idempiere.zk.iceblue_c.theme` (`theme.css.dsp` and `adwindow.css.dsp`) and `org.idempiere.zk.breeze.theme` (`adwindow.css.dsp`) using `.adwindow-breadcrumb-summary`, `.adwindow-breadcrumb-info-btn`, and `.adwindow-breadcrumb-parent-popup*`.

## Migration impact

None. This change requires no Application Dictionary or database migration scripts, and existing `BreadCrumb` public method signatures and component IDs remain backward compatible.

## Related tickets

- [IDEMPIERE-7245](https://idempiere.atlassian.net/browse/IDEMPIERE-7245)
