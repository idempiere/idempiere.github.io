---
sidebar_label: Interactive Info Window Builder
description: Visual 4-step builder for creating, editing, and tenant-customizing Info Windows with guided foreign-key joins, smart column defaults, and in-memory live preview.
tags:
  - user-experience
  - application-dictionary
applies_to: ">=14"
last_reviewed: 2026-12-22
---

# Interactive info window builder

**Goal:** User Experience / Application Dictionary  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7269](https://idempiere.atlassian.net/browse/IDEMPIERE-7269)  
**Version:** iDempiere 14

## The problem

Creating or customizing an Info Window (`AD_InfoWindow`) in iDempiere previously required working across multiple Application Dictionary windows and manual steps:

- Writing `FromClause`, `WhereClause`, `OrderByClause`, and `OtherClause` SQL by hand.
- Creating every `AD_InfoColumn` row one by one, with SQL validation firing on each individual save.
- Manually wiring `AD_Window_ID` / `PO_Window_ID`, `AD_InfoProcess`, `AD_InfoRelated`, `AD_Menu` (+ `AD_TreeNodeMM`), and manual role access (`AD_InfoWindow_Access`).
- Repeatedly saving partial changes and switching windows just to verify layout, search criteria, and generated SQL.
- Similarly, tenant administrators customizing an Info Window via **Info Window Customization** (`AD_UserDef_Info`) had to maintain separate header, column, and related override tabs without a visual editor or live preview.

## What changed

iDempiere 14 adds the **Interactive Info Window Builder**, a 4-step visual wizard and editor backed by a reusable, unit-testable builder engine in `org.adempiere.base`. It supports both **System-level Info Window authoring (`AD_InfoWindow`)** and **Tenant-level Info Window Customization (`AD_UserDef_Info`)**.

### Entry points

The builder is exposed through a single form (`AD_Form_ID=200022`, `AccessLevel=6` *System+Client*) accessible from four places:

- **Application Menu (`Application Dictionary > Info Window Builder`)**: Opens in embedded tab mode with **New Info Window** and **Open Existing** controls.
- **Info Window toolbar (`AD_Tab_ID=842`)**: Opens in modal dialog mode pre-loaded with the current `AD_InfoWindow` record for editing.
- **Table and Column toolbar (`AD_Tab_ID=100`)**: Opens in modal dialog mode pre-seeded with smart defaults for the selected `AD_Table`.
- **Info Window Customization toolbar (`AD_Tab_ID=200280`)**: Automatically opens in **Tenant Customization mode** for the selected `AD_UserDef_Info` record.

### 4-step hybrid workflow

A clickable stepper bar and **Back** / **Next** navigation let you move freely between steps once a primary table is selected:

1. **Basics & Data Source**:
   - Configure `Name`, primary `AD_Table_ID`, primary alias, `EntityType`, `IsActive`, `Description`, and `Help`.
   - **Guided Table & Foreign-Key Join Builder**: Discovers foreign-key relationships from `AD_Column` metadata for all tables currently in the `FROM` clause, ranks business FKs ahead of audit columns, suggests unique short aliases and `INNER JOIN` vs `LEFT OUTER JOIN`, and lets you add or remove joins visually.
   - **Smart `FROM` Clause Parser**: When opening an existing Info Window (such as *Business Partner Info*), a balanced-parenthesis, keyword-aware parser populates the Join grid automatically for unaliased/aliased primary tables, `INNER JOIN`, `LEFT [OUTER] JOIN`, bare `JOIN`, unparenthesized `ON` clauses, and nested parentheses inside `ON (...)`. Complex constructs (`RIGHT`/`FULL`/`CROSS` joins, comma joins, or subqueries) fall back safely to **Edit Raw SQL** mode while still exposing parsed tables to the column picker.
   - Edit `FROM`, `WHERE`, `ORDER BY`, `OtherClause`, and `IsDistinct`, with an inline **Validate SQL** check.

2. **Columns & Criteria**:
   - **Available Columns Picker** (System mode): Filter by table alias or search by name, then use **Add Selected**, **Smart Defaults**, **Add All**, or **+ Custom SQL** to build the column list. Smart defaults automatically seed the key column, identifiers, selection columns, and priority business columns while excluding audit/unsuitable columns and applying sensible `QueryOperator`, `QueryFunction`, and `IsRange` defaults.
   - **Configured Columns Grid**: Reorder columns via drag-and-drop or **Move Up** / **Move Down**, and toggle `Name`, `Disp`, `Crit`, `Ident`, `Range`, `QueryOperator`, `QueryFunction`, `Sel#`, and `RO` inline (hovering over abbreviated headers displays the full translated element name).
   - **Collapsible Column Properties Inspector**: Edit advanced `AD_InfoColumn` properties (`SelectClause`, `ColumnName`, `AD_Element_ID`, `AD_Reference_ID`, `AD_Reference_Value_ID`, `AD_Val_Rule_ID`, `AD_FieldStyle_ID`, `DefaultValue`, `Placeholder`, `DisplayLogic`, `InputFieldValidation`, `Description`, `Help`, etc.).

3. **Options & Extras**:
   - **Display & Zoom**: `AD_Window_ID`, `PO_Window_ID`, `PagingSize`, `MaxQueryRecords`, `SeqNo`, `ImageURL`, `AD_CtxHelp_ID`, `IsDefault`, `IsShowInDashboard`, `IsLoadPageNum`.
   - **Menu** (System mode): Optionally create or update an `AD_Menu` (`Action=I`) and place it under any active summary folder in `AD_TreeNodeMM`.
   - **Processes** (System mode): Add and configure `AD_InfoProcess` rows (`AD_Process_ID`, `LayoutType`, `SeqNo`, `AD_InfoColumn_ID`, `DisplayLogic`).
   - **Related Info**: Configure `AD_InfoRelated` rows (`RelatedInfo_ID`, `Name`, `RelatedColumn_ID`, `ParentRelatedColumn_ID`, `SeqNo`, and `DisplayLogic`).
   - **Role Access** (System mode): Manage `AD_InfoWindow_Access` for active manual roles (`IsManual='Y'`).

4. **Live Preview & Save**:
   - Runs in-memory SQL validation (`WHERE (1=2)`) and embeds a live, read-only `PreviewInfoWindow` built from an unsaved `TransientInfoWindow` — zero database writes and zero migration script log noise until you click **Save** or **Save & Open**.
   - Strictly enforces the current authenticated session's `MRole.getDefault()` (no cross-tenant data access bypass).
   - Disables `New`, `Zoom`, and `AD_InfoProcess` execution in preview mode, provides a **Show Generated SQL** toggle, and displays a clear error banner if SQL validation or preview rendering fails.
   - **Save** and **Save & Open** persist the Info Window and all children atomically in a single transaction, reconciling added, updated, and deleted child rows cleanly.

### Tenant-level info window customization (`AD_UserDef_Info`)

When launched from the **Info Window Customization** toolbar button:

- Merges existing `AD_UserDef_Info`, `AD_UserDef_Info_Column`, and `AD_UserDef_Info_Related` overrides onto the base `AD_InfoWindow`.
- Locks System-only fields (`AD_Table_ID`, `EntityType`, `WhereClause`, `OrderByClause`, `OtherClause`, `IsDistinct`) and hides System-only tabs (Menu, Processes, Role Access) and the Available Columns picker.
- Removing a join in Step 1 automatically hides (`IsDisplayed='N'`, `IsQueryCriteria='N'`) columns referencing the removed join alias so validation and preview remain valid.
- Provides a per-column **Reset** button in the Column Properties Inspector to revert individual column overrides back to the base `AD_InfoColumn`.
- Runs Step 4's live preview directly against the authenticated tenant's real data before saving.
- Persists **diff-only** overrides on save — writing only fields that differ from the base `AD_InfoWindow` and deleting `AD_UserDef_Info_Column` / `AD_UserDef_Info_Related` rows that were reset back to base.

## How to use it

### Create a new Info Window (System)

1. Log in as **System Administrator**.
2. Open **Application Dictionary > Info Window Builder** (or click the **Info Window Builder** toolbar button on **Table and Column**).
3. In **Step 1**, select a primary table (for example, `C_Order`), optionally add suggested FK joins (such as `C_BPartner`), and click **Validate SQL**.
4. In **Step 2**, review the seeded smart default columns, add additional columns from joined tables, reorder columns, and adjust query criteria or inspector properties.
5. In **Step 3**, configure Zoom windows, optional Menu creation under a summary folder, Processes, Related Info, and manual role access.
6. In **Step 4**, verify the live preview and generated SQL, then click **Save** or **Save & Open**.

![Create a new Info Window from Table and Column using the Info Window Builder](/img/docs/new-features/v14/info-window-builder-create-from-table.jpg)

### Edit an existing info window (System)

1. Open the **Info Window** window, select an existing Info Window (such as *Business Partner Info*), and click the **Info Window Builder** toolbar button (or choose it from **Open Existing** when launched from the Menu).
2. Review or modify joins, columns, criteria, and options across Steps 1–3.
3. Verify in **Step 4** and save.

![Edit an existing Info Window across all 4 steps in the Info Window Builder](/img/docs/new-features/v14/info-window-builder-edit-existing.jpg)

### Customize an info window (Tenant)

1. Log in as a Tenant Administrator and open **Info Window Customization**.
2. Create or select an `AD_UserDef_Info` record for the target Info Window (with optional Role, User, or Language scope) and save the header.
3. Click the **Info Window Builder** toolbar button.
4. Customize header fields, joins, column labels/visibility/order/criteria, or related info `DisplayLogic`, and preview live against your tenant's data in **Step 4**.
5. Click **Save** or **Save & Open** to store only the changed overrides.

![Customize an Info Window for a tenant by removing joins and saving diff-only overrides](/img/docs/new-features/v14/info-window-builder-tenant-customization.jpg)

## Technical notes

- **Core engine (`org.adempiere.base`, exported package `org.idempiere.ad.infowindow`)**:
  - `InfoWindowBuilderModel`: Serializable builder model and DTOs (`JoinSpec`, `JoinSuggestion`, `InfoColumnSpec`, `InfoProcessSpec`, `InfoRelatedSpec`, `ValidationResult`).
  - `TransientInfoWindow`: In-memory `MInfoWindow` subclass overriding `get_Translation`, `getInfoColumns*`, `getInfoProcess`, and `getInfoRelated`.
  - `InfoWindowBuilderService`: Stateless service for table seeding, loading (`loadFromExisting`, `loadFromUserDefInfo`), `FROM` parsing, FK join discovery, in-memory validation, and atomic transactional persistence (`save`, `saveUserDefInfo`).
- **ZK UI (`org.adempiere.ui.zk`)**:
  - `PreviewInfoWindow`: Embedded read-only `InfoWindow` subclass backed by `TransientInfoWindow`.
  - `WInfoWindowBuilderForm` & `WInfoWindowBuilder`: `ADForm` wrapper and 4-step ZK controller (`@Form`).
- **Theme CSS**:
  - Added `info-window-builder.css.dsp` and updated `theme.css.dsp` and `lang-addon.xml` in both `org.idempiere.zk.iceblue_c.theme` and `org.idempiere.zk.breeze.theme`.
- **Unit tests (`org.idempiere.test`)**:
  - `org.idempiere.test.model.InfoWindowBuilderServiceTest` covers smart defaults, FK join discovery, in-memory validation, full save/load/reconciliation round-trip, complex `FROM` fallback, seeded *Business Partner Info* `FROM` parsing, and `AD_UserDef_Info` diff-only customization round-trip.

## Migration impact

- **Migration scripts**: `migration/iD14/{postgresql,oracle}/202612220544_IDEMPIERE-7269.sql` adds `AD_Form` (`200022`), `AD_Process` (`200175`), `AD_Menu` (`200257`) under *Application Dictionary*, three `AD_ToolBarButton` records (`200143` on *Info Window*, `200144` on *Table and Column*, `200145` on *Info Window Customization*), and `InfoWindowBuilder_*` `AD_Message` entries.
- **No database DDL changes**: No tables or columns are added or altered, and existing `InfoWindow` / `MInfoWindow` public APIs remain completely backward compatible.

## Related tickets

- [IDEMPIERE-7269](https://idempiere.atlassian.net/browse/IDEMPIERE-7269)
