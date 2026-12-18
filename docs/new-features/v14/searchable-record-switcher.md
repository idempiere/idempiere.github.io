---
sidebar_label: Searchable Record Switcher
sidebar_position: 10
description: Filter and jump directly to loaded records from the AD Window breadcrumb bar using a searchable popup or Alt+J.
tags:
  - user-experience
applies_to: ">=14"
last_reviewed: 2026-12-10
---

# Searchable record switcher

**Goal:** User Experience  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7253](https://idempiere.atlassian.net/browse/IDEMPIERE-7253)  
**Version:** iDempiere 14

## The problem

When working in Form View on a tab with multiple loaded records, moving from one record to a non-adjacent record requires either clicking the Next and Previous buttons repeatedly, toggling back to Grid View and re-finding the row, or running a new Find query. This slows down review and data-entry workflows, especially on tabs with a left tree view or many columns.

## What changed

A searchable record switcher popup is now available directly from the AD Window breadcrumb bar. A dropdown button (`BtnRecordSwitcher`) sits next to the record counter (`current / total`), leaving the record counter click behavior unchanged for opening the Record Info ("Who") dialog.

Key capabilities:

- **Quick open:** Click the dropdown button next to the record counter or press `Alt+J`.
- **Instant substring filter:** Type any text in the auto-focused input box to filter the currently loaded records in real time. Matching is case-insensitive across the row number, title, subtitle, and document status label.
- **Direct row jump:** Type `#` followed by a 1-based row number (for example, `#15`) and press `Enter` to jump directly to that row.
- **Keyboard navigation:** Use `Up` and `Down` arrow keys to move through results, `Enter` to navigate to the highlighted record, and `Esc` to close the popup and return focus to the last active field.
- **Compact record summary:** Each item displays the 1-based row number, a title, an optional Document Status (`DocStatus`) badge, and a subtitle. Inactive records (`IsActive = N`) are visually dimmed.
- **Safe navigation:** Selecting a record saves pending changes through the standard save-and-navigate flow before moving to the target row.
- **Works across layouts:** Because the switcher is anchored to the breadcrumb bar, it works in Form View, Grid View, tabs with a left tree view, and narrow or mobile viewports.

### How record summaries are built

- **Title:** Built from the table's identifier columns (`MTable.getIdentifierColumns()`), separated by ` - `. If a table has no eligible identifier columns on the tab, the first visible grid column is used.
- **Subtitle:** Built from up to three additional visible grid columns, separated by ` · `. If the user has saved a grid layout in `AD_Tab_Customization` (`MTabCustomization`), that column order is respected; otherwise the tab's default grid sequence (`SeqNoGrid`) is used.
- **Field formatting and security:** Lookup values show their display text, dates and numbers use their display format, hidden fields (via display logic) are omitted, encrypted and obscured fields are excluded from summaries and search, and displayed title and subtitle segments are truncated to 60 characters while full text remains searchable.
- **Result cap and non-blocking filter:** Up to 50 items are rendered at a time to keep the popup fast on large result sets. Filtering scans only rows already loaded in memory (`GridTable.isRowLoaded(int)`) so it does not block on background loading or virtual-table database fetches. When unfiltered and more than 50 rows are loaded, the popup opens on the 50-row window containing the current record. The footer shows the number of displayed and matching rows.

### Availability

The switcher button and `Alt+J` shortcut are enabled automatically whenever the active tab has more than one loaded row and is not a sort tab. No Application Dictionary or System Configurator setup is required.

## How to use it

1. Open any window that has more than one loaded record (for example, the Business Partner or Sales Order window).
2. Click the dropdown button next to the record counter (`1 / N`) in the breadcrumb bar, or press `Alt+J`.
3. Type text to filter the loaded records, or type `#` and a row number (such as `#10`) to jump to a specific row.
4. Use the `Up` and `Down` arrow keys to highlight a record and press `Enter`, or click a record to navigate to it.
5. Press `Esc` to close the popup without changing the current record.

![Searchable record switcher](/img/docs/new-features/v14/searchable-record-switcher.png)

## Technical notes

The feature adds the following classes and methods in `org.adempiere.ui.zk`:

- `org.compiere.model.GridTable.isRowLoaded(int)`: Checks whether a row is loaded in memory without blocking on background loading or triggering a virtual buffer database fetch.
- `org.adempiere.webui.adwindow.RecordSummaryBuilder`: Builds and caches `RecordSummary` entries from a `GridTab`, evaluates `#N` row jumps via `parseDirectRowJump(String)`, and filters loaded rows via `filter(String, int)`.
- `org.adempiere.webui.adwindow.RecordSwitcherPopup`: ZK `Popup` component anchored to the breadcrumb switcher button with filter input, keyboard navigation, and match count footer.
- `BreadCrumb.openRecordSwitcher()`: Opens the switcher popup for the active `GridTab`.
- `AbstractADWindowContent.onRecordNavigate(GridTab, int, Callback<Boolean>)`: Runs `saveAndNavigate` before navigating the target `GridTab` to the requested row index.
- `AdempiereWebUI`: Registers `@j` (`Alt+J`) on the global `Keylistener`.

Theme styles for the button, popup, and item states (`.breadcrumb-switcher-btn`, `.record-switcher-*`, `.record-card-*`) are included in both the `iceblue_c` and `breeze` themes (`adwindow.css.dsp`).

## Migration impact

None. The feature requires no Application Dictionary changes or migration scripts, and existing breadcrumb navigation and Record Info ("Who") behavior remain unchanged.

## Related tickets

- [IDEMPIERE-7253](https://idempiere.atlassian.net/browse/IDEMPIERE-7253)
