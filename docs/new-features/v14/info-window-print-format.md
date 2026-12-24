---
sidebar_label: Info Window Print Format
sidebar_position: 11
description: Use an Info Window as the data source for tabular and form print formats, including related info sub-reports.
tags:
  - reporting
  - user-experience
applies_to: ">=14"
last_reviewed: 2026-12-24
---

# Use Info Window as data source for print format

**Goal:** Functional / Reporting  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7270](https://idempiere.atlassian.net/browse/IDEMPIERE-7270)  
**Version:** iDempiere 14

## The problem

Previously, Print Formats could only be backed by a database table (`AD_Table`) or a Report View (`AD_ReportView`). Info Windows already define rich, user-customizable queries with joins, calculated columns, query criteria, role access rules, and related info definitions—making it necessary to duplicate that logic as a SQL view and Report View whenever users wanted formatted PDF, Excel, or HTML reports directly from an Info Window.

## What changed

You can now use an **Info Window** (`AD_InfoWindow`) directly as the data source for a Print Format (`AD_PrintFormat`), supporting both **tabular** reports and **Form** reports with embedded **Related Info** sub-reports.

![Overview of generating and editing Info Window Print Formats](/img/docs/new-features/v14/info-window-print-format.jpg)

Key capabilities:

- **Direct reporting from Info Windows:** A **Report** button is available in Info Windows (both standalone and lookup modes; omitted in auto-complete). Users can run an existing Info Window print format, create a new report (`** New Report **`), export directly to a chosen file format, restrict output to **Selected Rows Only**, and toggle **All Columns**.
- **Related Info sub-reports (Form type):** When creating a `** New Report **` from an Info Window that has accessible **Info Related** entries (such as *Orders* or *Invoices* on *Business Partner Info*), the report dialog displays **Info Related (Form)** checkboxes. Selecting one or more creates a Form print format with a two-column header layout, page break per record, divider lines, section headings, and embedded child sub-reports.
- **Print Format window support:** New fields allow creating and maintaining Info Window-backed Print Formats and linking Format Items to **Info Column** or **Info Related** records.
- **Interactive criteria filtering:** In the ZK Report Viewer, the **Find** button opens an Info Window query criteria dialog built from the Info Window's query criteria columns (`IsQueryCriteria = Y`) using bound SQL parameters.
- **Role and column security:** Access checks enforce `MRole.getInfoAccess` and `MInfoColumn.isColumnAccess`. Info Window print formats are isolated from standard table-based print format lists (`AD_InfoWindow_ID IS NULL`).
- **Context and lookup handling:** Tab-specific Info Window context prefixes (`@1113|Var@`) are automatically rewritten to `@Var@` so Print Formats resolve values from window, global, or criteria context (with typed `NULL` fallback for unresolved select expressions). Query-criteria columns with literal `SelectClause = '0'` (such as `M_Warehouse_ID` in Product Info) resolve `@ColumnName@` from context when set. Chosen multiple selection table references whose `AD_Display` points to a key or UUID column (such as `C_BPartner (Trx)`) resolve the referenced table's identifier columns so display names are shown instead of raw IDs.

## Application dictionary changes

| Table | Column | Purpose |
| --- | --- | --- |
| `AD_PrintFormat` | `IsUseInfoWindow` | Yes/No flag (**Use Info Window**, default `N`, mandatory, non-updatable) controlling Info Window mode. |
| `AD_PrintFormat` | `AD_InfoWindow_ID` | Links the Print Format to an `AD_InfoWindow` (nullable; required and enabled when `IsUseInfoWindow = Y`; makes **Table** and **Report View** read-only). |
| `AD_PrintFormatItem` | `AD_InfoColumn_ID` | Links a Format Item to an `AD_InfoColumn` from the parent Info Window (`AD_Val_Rule` `200065`); read-only when `AD_InfoRelated_ID` is set. |
| `AD_PrintFormatItem` | `AD_InfoRelated_ID` | Links a `Print Format` item to an `AD_InfoRelated` definition (`AD_Val_Rule` `200141`); displayed when `AD_InfoWindow_ID > 0` and `PrintFormatType = P`. |
| `AD_Process_Para` | `AD_InfoWindow_ID` | Added to the **Copy/Create** process (`AD_Process_ID = 192`); shown when `IsUseInfoWindow = Y`, while `AD_Table_ID` is shown when `IsUseInfoWindow = N`. |
| `AD_Message` | `SelectedRowsOnly` | Label for the **Selected Rows Only** option in the Info Window Report dialog. |

## How to use it

### Generate a report from an Info Window

1. Open an Info Window (for example, **Business Partner Info**) and run a query.
2. Click the **Report** button in the toolbar.
3. In the Report dialog, choose an existing Info Window print format or select **`** New Report **`**.
4. Optionally configure:
   - **Selected Rows Only** — include only the currently selected rows (chunked `IN` filters are used for Oracle's 1000-element limit).
   - **Info Related (Form)** — available when **`** New Report **`** is selected and the Info Window has accessible related info entries; generates a Form layout with embedded sub-reports (for example, **Orders**).
   - **All Columns** — include all active non-excluded Info Columns regardless of `IsDisplayed`.
   - **Export** — export directly using the selected renderer format.
5. Click **OK** to open the report in the Report Viewer or download the exported file.

### Edit a print format (Form type)

1. Open the **Print Format** window and select or create a format with **Use Info Window** checked and **Form** checked.
2. Select the **Info Window** (for example, **Business Partner Info**). **Table** and **Report View** become read-only.
3. Open the **Format Item** tab and add or adjust related info sub-report items:
   - **Format Type:** `Print Format`
   - **Included Print Format:** select the child Info Window print format (for example, **Order Info**)
   - **Info Related:** select the matching relation (for example, **Orders**)

### Edit a print format (Tabular type)

1. Open the **Print Format** window and create or edit a format with **Use Info Window** checked and **Form** unchecked.
2. Select the **Info Window** (for example, **Business Partner Info**).
3. Open the **Format Item** tab and configure column items:
   - **Format Type:** `Field`
   - **Info Column:** select the target column from the Info Window.

## Output format behavior

| Format | Behavior for Form + Related Info |
| --- | --- |
| **PDF / Print** | Renders the two-column Form header grid (left-aligned labels with `:` and values, checkboxes positioned next to labels), divider line, section title, and embedded related info sub-report tables with page break per record. |
| **Excel (`XLSX` / `XLS`)** | Renders a clean label/value two-column header grid (resetting column position on each new line without overwriting prior values), expands row height for multiline cells, and loads related info child `PrintData` per parent row. |
| **HTML, Datatable, Pivot** | Render flat tabular views. `AD_InfoRelated_ID` sub-report items are omitted so raw parent key IDs are not displayed in a flat column. Numeric Info Column headers receive numeric alignment in HTML and Datatable. |

## Technical notes

- **Model & validation (`org.adempiere.base`):**
  - `MPrintFormat`: enforces mutual exclusivity between `AD_InfoWindow_ID` and `AD_ReportView_ID`, syncs `AD_Table_ID`, validates `MInfoWindow.isValid()`, provides `createFromInfoWindow(...)` overloads (including `int[] infoRelatedIds`), `getAccessibleInfoRelated(...)`, and isolates table-based print format queries with `AD_InfoWindow_ID IS NULL`.
  - `MPrintFormatItem`: caches `AD_InfoColumn` names in `s_infoColumns`, validates `AD_InfoRelated_ID` (falling back to the parent base table primary key when `ParentRelatedColumn_ID` is null), and provides `createFromInfoColumn(...)`, `createFromInfoRelated(...)`, `createFormDividerLine(...)`, and `createFormSectionTitle(...)`.
  - `CalloutPrintFormat`: synchronizes `AD_Table_ID`, clears mutually exclusive datasource fields, and defaults `Name`/`PrintName` from `AD_InfoColumn` / `AD_Element`.
- **Query & rendering engine (`org.adempiere.base`, `org.adempiere.ui`, `org.idempiere.zk.datatable`, `org.idempiere.zk.pivot`):**
  - `DataEngine`: builds a PostgreSQL- and Oracle-compatible derived-table inline view (`FROM (<innerSQL>) <tableName>`, without `AS`), applies `MUserDefInfo.getBestMatch`, handles duplicate column names with `ic_<id>` aliases, supports `IsDistinct`, projects the parent primary key when needed by `AD_InfoRelated_ID` or outer `MQuery`, rewrites `@1113|Var@` context tokens, resolves constant-`0` criteria columns, and resolves identifier columns for `ChosenMultipleSelection` table references whose `AD_Display` points to a key/UUID column.
  - `LayoutEngine`: exposes `loadChildPrintData(...)` to load child `PrintData` for both column-based and `AD_InfoRelated_ID` sub-reports; reused by `PrintDataXLSXExporter` and `PrintDataExcelExporter` for per-row child data.
  - `AbstractXLSXExporter`, `PrintDataXLSXExporter`, `PrintDataExcelExporter`: skip pre-creating rows when `isForm()` (preventing `SXSSFSheet` already-flushed errors), reset `previousCol` on `isNextLine()`, track `m_previousFormCol` past the value cell, suppress stray labels on non-image `Print Format` items, and expand row height for multiline Form cells.
  - `HTMLReportRenderer`, `DatatableReportRenderer`, `PivotReportRenderer`: use null-safe `"Record_ID".equals(item.getColumnName())` checks (HTML/Datatable) and skip `item.isTypePrintFormat() && item.getAD_InfoRelated_ID() > 0`.
  - `MQuery.get(ctx, AD_PInstance_ID, TableName, AD_InfoWindow_ID)`, `ReportEngine`, `ReportCtl`, `ServerReportCtl`, `MPrintFormatProcess`, `PrintFormatUtil`: updated to support `AD_InfoWindow_ID`.
- **ZK Web UI (`org.adempiere.ui.zk`):**
  - `InfoWindow`, `InfoWindowReportAction`, `InfoQueryCriteriaDialog`, `ZkReportViewer`, `ReportFormatLoader`, `AbstractProcessDialog`.

## Migration impact

Migration scripts are provided under `migration/iD14/{postgresql,oracle}/` (`202612221923`, `202612222031`, `202612222057`, `202612222200`, `202612222237_IDEMPIERE-7270.sql`). Existing table-based and Report View-based Print Formats are unaffected because `IsUseInfoWindow` defaults to `N` and `AD_InfoWindow_ID` defaults to `NULL`.

## Related tickets

- [IDEMPIERE-7270](https://idempiere.atlassian.net/browse/IDEMPIERE-7270)
- [IDEMPIERE-7227](https://idempiere.atlassian.net/browse/IDEMPIERE-7227)
