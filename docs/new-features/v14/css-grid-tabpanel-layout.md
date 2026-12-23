---
sidebar_label: Pluggable CSS Grid Tab Layout
sidebar_position: 10
description: Pluggable, responsive CSS Grid form layout engine for ADTabpanel with optional structured JSON LayoutConfig, and upgraded Tab Editor visual/JSON designer.
tags:
  - user-experience
applies_to: ">=14"
last_reviewed: 2026-12-16
---

# Pluggable CSS grid layout and JSON layout configuration for form

**Goal:** Usability, Customization, Technical  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7258](https://idempiere.atlassian.net/browse/IDEMPIERE-7258)  
**Version:** iDempiere 14

## The problem

`ADTabpanel` previously rendered all single-row forms using a fixed ZK `Grid` (HTML table) based on flat `AD_Field` coordinates (`SeqNo`, `IsSameLine`, `XPosition`, `ColumnSpan`, `NumLines`). This made several common ERP form patterns difficult or impossible without custom ZK forms:

- Side-by-side cards or multi-column summary panels next to detail fields
- Fields spanning multiple rows (`RowSpan`) or overriding label placement per field
- In-flow tab containers positioned anywhere in the form (previously all `Tab` field groups were forced into a single `Tabbox` at the bottom)
- Modern flat section styling, cards, and accordions
- Client-side responsive reflow when the browser window or detail pane is resized

## What changed

`ADTabpanel` now delegates form layout rendering and dynamic visibility updates to a pluggable strategy interface (`IADTabpanelLayout`) resolved through an OSGi service factory (`IADTabpanelLayoutFactory`):

- **Grid (Legacy) (`G`):** Keeps the existing ZK `Grid` rendering, `ADTabpanel.form`, and `allCollapsibleGroups` unchanged for full backward compatibility.
- **CSS Grid (`C`):** A responsive CSS Grid + CSS `@container` layout engine (`CssGridTabpanelLayout`) supporting two authoring modes:
  1. **Relational Hybrid Mode** (when `LayoutConfig` is empty), renders existing `AD_Field` metadata with CSS Grid, honoring `XPosition`, `ColumnSpan`, `RowSpan`, `LabelPlacement`, and `AD_FieldGroup` types (`Label`, `Collapse`, in-flow `Tab`, `Card`, `Accordion`).
  2. **Structured JSON Mode** (when `LayoutConfig` is populated), renders a composable layout tree of grids, cards, collapsible sections, accordions, in-flow tabs, individual fields, field groups, spacers, and dividers.
- **Upgraded Tab Editor (`WTabEditor`):** Adds `FormLayoutType`, `RowSpan`, and `LabelPlacement` controls alongside a built-in visual container tree designer, a schema-aware CodeMirror JSON editor (`JsonCodeEditor`) with live validation and tab-specific autocompletion, a starter JSON generator, and Desktop/Tablet/Mobile live preview.
- **Reusable JSON Editor (`WJsonEditorDialog` & `JsonCodeEditor`):** All `DisplayType.JSON` fields now open a dedicated CodeMirror 6 + `vscode-json-languageservice` popup dialog (with syntax highlighting, folding, formatting, and optional JSON Schema autocompletion/hover docs/validation) instead of the plain Text/HTML dialog.

![Comparison of Original Grid Layout, CSS Grid Layout, and JSON Layout Config with Tab Editor](/img/docs/new-features/v14/CssGridTabpanelLayout_Overview.jpg)

## Configuration and resolution precedence

### System and Application Dictionary settings

| Location | Column / Key | Description |
| --- | --- | --- |
| `AD_SysConfig` | `ZK_TABPANEL_LAYOUT` | Default form layout engine (`G` Grid Legacy, `C` CSS Grid, or custom OSGi layout key). Defaults to `G`. |
| `AD_Tab` / `AD_UserDef_Tab` | `FormLayoutType` | Per-tab (or Window Customization) layout engine override (`G` or `C` or custom OSGi layout type). Leave blank to inherit. |
| `AD_Tab` / `AD_UserDef_Tab` | `LayoutConfig` | Optional structured JSON layout definition (`JSONB` on PostgreSQL, `CLOB CHECK (IS JSON)` on Oracle). A non-empty `AD_UserDef_Tab.LayoutConfig` fully replaces `AD_Tab.LayoutConfig`. |
| `AD_Field` / `AD_UserDef_Field` | `RowSpan` | Number of CSS Grid rows a field occupies (default `1`). |
| `AD_Field` / `AD_UserDef_Field` | `LabelPlacement` | Per-field label position override: `L` (Left), `A` (Above), `N` (None). |
| `AD_FieldGroup` | `FieldGroupType` | Added `R` (Card) and `A` (Accordion) alongside existing `L` (Label), `C` (Collapse), `T` (Tab), and `D` (Do Nothing). |

### How `FormLayoutType` and `LayoutConfig` interact

Layout resolution follows this precedence order:

1. `AD_UserDef_Tab.FormLayoutType`
2. `AD_Tab.FormLayoutType`
3. Auto-detect `C` (CSS Grid) if the effective `LayoutConfig` JSON is non-empty
4. `MSysConfig.ZK_TABPANEL_LAYOUT` (default `G`)
5. OSGi `IADTabpanelLayoutFactory` lookup (falls back to `GridTabpanelLayout` if no factory matches)

| `FormLayoutType` | `LayoutConfig` | Effective behavior |
| --- | --- | --- |
| Blank (inherit) | Empty | Uses `ZK_TABPANEL_LAYOUT` (default `G` Legacy Grid) |
| Blank (inherit) | Non-empty JSON | Auto-detects `C` (CSS Grid) and renders the JSON layout |
| `C` (CSS Grid) | Empty | Renders CSS Grid in **Relational Hybrid Mode** |
| `C` (CSS Grid) | Non-empty JSON | Renders CSS Grid in **Structured JSON Mode** |
| `G` (Grid Legacy) | Empty or Non-empty | Forces **Grid (Legacy)** and ignores `LayoutConfig` (instant fallback without deleting saved JSON) |

## Structured JSON layout configuration reference

A machine-readable JSON Schema (Draft 2020-12) for `LayoutConfig` v1 is published as a static resource:

- **Schema file:** [tab-layout-config.v1.schema.json](/schemas/tab-layout-config.v1.schema.json)
- **Editor integration:** Add `"$schema": "https://docs.idempiere.org/schemas/tab-layout-config.v1.schema.json"` at the top of a layout JSON file for autocompletion and validation in VS Code, IntelliJ, or other JSON Schema–aware editors.

### Root properties

| Property | Type | Default | Description |
| --- | --- | --- | --- |
| `version` | integer | `1` | Schema version (currently `1`). |
| `columns` | integer | `12` | Default CSS Grid column count (`1`–`24`). |
| `columnTemplate` | string || Optional custom `grid-template-columns` value (e.g., `2fr 1fr`). |
| `gap` | string || CSS gap length or row/column pair (e.g., `8px 12px`, `0.75rem`). |
| `density` | string | `"comfortable"` | Spacing preset: `"compact"`, `"comfortable"`, or `"spacious"`. |
| `labelPlacement` | string | `"left"` | Default label placement: `"left"`, `"above"`, or `"none"`. |
| `labelWidth` | string | `"150px"` | CSS width for left-aligned labels (e.g., `150px`, `clamp(110px, 28%, 170px)`). |
| `reflowHidden` | boolean | `false` | Controls whether hidden fields reflow in the grid. |
| `unreferencedFields` | string | `"append"` | Handling for displayed `AD_Field`s not referenced in `items`: `"append"` (append at bottom) or `"hide"`. |
| `mobileMode` | string | `"responsive"` | Mobile device behavior: `"responsive"` (collapse JSON layout via breakpoints, hiding spacers and tightening padding), `"relational"` (fall back to relational CSS Grid field order on mobile), or `"legacy"` (fall back to legacy Grid on mobile). |
| `breakpoints` | object || Optional map of named `@container` breakpoints (`maxWidth` in px, `columns`, `labelPlacement`). |
| `items` | array | `[]` | Ordered list of layout nodes. |

### Supported node types

| `type` | Purpose | Key properties |
| --- | --- | --- |
| `grid` | Nested CSS Grid container | `columns`, `columnTemplate`, `gap`, `colSpan`, `rowSpan`, `colStart`, `labelPlacement`, `labelWidth`, `sclass`, `displayLogic`, `items` |
| `section` | Visual grouping container | `variant` (`"plain"`, `"label"`, `"collapsible"`, `"card"`, `"accordion"`), `title` (supports `@Message@` translation), `collapsed` (boolean), `exclusive` (boolean, for `accordion`), `columns`, `colSpan`, `sclass`, `displayLogic`, `items` |
| `tabs` | In-flow tabbed container | `colSpan`, `sclass`, `displayLogic`, `items` (must contain `tab` nodes) |
| `tab` | Single tab page inside `tabs` | `title` (supports `@Message@`), `columns`, `labelPlacement`, `displayLogic`, `items` |
| `field` | Places a single `AD_Field` | `columnName` (required), `colSpan`, `rowSpan`, `colStart`, `labelPlacement`, `sclass` |
| `fieldGroup` | Places all remaining fields belonging to an `AD_FieldGroup` | `fieldGroupUU` (preferred, translation/2Pack-safe) or `fieldGroup` (name fallback), `columns`, `colSpan`, `labelPlacement` |
| `remaining` | Explicit placeholder for all unreferenced displayed fields | `title`, `columns`, `colSpan`, `displayLogic` |
| `spacer` | Empty grid track spacer | `colSpan`, `rowSpan` |
| `divider` | Full-width horizontal separator | `colSpan`, `sclass` |

### Example: Sales Order header layout

```json
{
  "version": 1,
  "columns": 12,
  "gap": "8px 12px",
  "density": "comfortable",
  "labelPlacement": "left",
  "labelWidth": "140px",
  "unreferencedFields": "append",
  "breakpoints": {
    "md": { "maxWidth": 900, "columns": 6 },
    "sm": { "maxWidth": 600, "columns": 1, "labelPlacement": "above" }
  },
  "items": [
    {
      "type": "grid",
      "columns": 12,
      "colSpan": 12,
      "items": [
        {
          "type": "section",
          "variant": "card",
          "title": "@C_Order_ID@",
          "colSpan": 8,
          "columns": 8,
          "items": [
            { "type": "field", "columnName": "AD_Org_ID", "colSpan": 4 },
            { "type": "field", "columnName": "DocumentNo", "colSpan": 4 },
            { "type": "field", "columnName": "C_DocTypeTarget_ID", "colSpan": 4 },
            { "type": "field", "columnName": "DateOrdered", "colSpan": 4 },
            { "type": "field", "columnName": "C_BPartner_ID", "colSpan": 4 },
            { "type": "field", "columnName": "C_BPartner_Location_ID", "colSpan": 4 },
            { "type": "field", "columnName": "Description", "colSpan": 8, "labelPlacement": "above" }
          ]
        },
        {
          "type": "section",
          "variant": "card",
          "title": "@Totals@",
          "colSpan": 4,
          "columns": 4,
          "items": [
            { "type": "field", "columnName": "TotalLines", "colSpan": 4 },
            { "type": "field", "columnName": "GrandTotal", "colSpan": 4 },
            { "type": "field", "columnName": "DocStatus", "colSpan": 4 },
            { "type": "field", "columnName": "DocAction", "colSpan": 4, "labelPlacement": "none" }
          ]
        }
      ]
    },
    {
      "type": "tabs",
      "colSpan": 12,
      "items": [
        {
          "type": "tab",
          "title": "@Delivery@",
          "columns": 12,
          "items": [
            { "type": "fieldGroup", "fieldGroup": "Delivery", "colSpan": 12 }
          ]
        },
        {
          "type": "tab",
          "title": "@Invoicing@",
          "columns": 12,
          "items": [
            { "type": "fieldGroup", "fieldGroup": "Invoicing", "colSpan": 12 }
          ]
        },
        {
          "type": "tab",
          "title": "@Other@",
          "columns": 12,
          "items": [
            { "type": "remaining", "colSpan": 12 }
          ]
        }
      ]
    }
  ]
}
```

### Validation and style sheet safety

`LayoutConfigEventHandler` (`org.idempiere.ui.zk.json.layout`) validates `MTab` and `MUserDefTab` `LayoutConfig` on `PO_BEFORE_NEW` and `PO_BEFORE_CHANGE` via `LayoutValidator` and rejects invalid configurations with `InvalidLayoutConfig`:

- Verifies JSON syntax, strict types, PostgreSQL `JSONB` numeric bounds, schema version, node types, section variants, required attributes (`columnName` on `field`, `fieldGroupUU` or `fieldGroup` on `fieldGroup`), and valid child types inside `tabs` and `accordion`.
- Enforces bounds (`columns`, `colStart`, `colSpan`, `rowSpan` within `1..24`, maximum nesting depth `12`, monotonic breakpoint widths/columns).
- Sanitizes CSS-facing properties (`sclass`, `gap`, `labelWidth`, `columnTemplate`) to reject injection tokens such as `;`, `{`, `}`, `url(...)`, `expression(...)`, unbalanced parentheses, and quotes.

## Authoring layouts in tab editor

Open **Tab Editor** from any `AD_Tab` (Window, Tab & Field) or `AD_UserDef_Tab` (Window Customization):

1. Choose **Form Layout Type** in the top layout toolbar (`Default`, `Grid (Legacy)`, or `CSS Grid`).
2. Adjust per-field **Row Span** and **Label Placement** in the field property panel when needed.
3. Click **Generate JSON from Fields** to convert the tab's existing `AD_Field` layout and field groups into a starter `LayoutConfig` JSON.
   - On `AD_UserDef_Tab`, click **Copy from Tab** to copy the base tab's `LayoutConfig` as a starting point.
   - Click **Reset JSON** at any time to clear `LayoutConfig`. If the base tab has no `LayoutConfig`, the tab shows the relational field layout. If the base tab has `LayoutConfig`, the tab inherits that JSON. To show the relational field layout in that case, set **Form Layout Type** to `Grid (Legacy)`.
4. Use the **Visual Layout** tab to add containers (`Grid`, `Card Section`, `Collapsible Section`, `Label Section`, `Accordion`, `Tabs Container`, `Tab Page`, `Field Group`, `Remaining Fields`, `Divider`, `Spacer`), drag-and-drop fields from the visible field list into containers, reorder nodes, and edit node properties.
5. Switch to **JSON Source & Preview** to inspect/edit formatted JSON in the CodeMirror editor (with JSON Schema autocompletion including the tab's `columnName` and `fieldGroup` values, hover documentation, inline diagnostics, and *Format JSON*), and preview the live CSS Grid output across **Desktop (1200px)**, **Tablet (768px)**, and **Mobile (390px)** widths.

## Adding a custom layout engine in a plugin

Plugins can register custom form layout engines without modifying core:

1. Implement `org.adempiere.webui.adwindow.IADTabpanelLayout`.
2. Implement `org.adempiere.webui.factory.IADTabpanelLayoutFactory` and register it as an OSGi service (higher `service.ranking` is queried first).
3. Add a list value for your layout key to reference `AD_Tab LayoutType` (`AD_Reference_ID=200291`) if you want administrators to pick it from `FormLayoutType`.

```java
@Component(service = IADTabpanelLayoutFactory.class, property = "service.ranking:Integer=100")
public class CustomTabpanelLayoutFactory implements IADTabpanelLayoutFactory {

	@Override
	public IADTabpanelLayout getLayout(String layoutType, GridTab gridTab) {
		if ("CUSTOM".equals(layoutType)) {
			return new CustomTabpanelLayout();
		}
		return null;
	}
}
```

`Extensions.getADTabpanelLayout(layoutType, gridTab)` queries registered factories in descending `service.ranking` order and falls back to `GridTabpanelLayout` if none returns a layout.

## Registering a JSON Schema for `DisplayType.JSON` fields

`WJsonEditor` opens `WJsonEditorDialog` (backed by `JsonCodeEditor`) for any `DisplayType.JSON` field and resolves an optional JSON Schema via `Core.getJsonSchema("TableName.ColumnName")`. Two hooks are supported:

1. **`@JsonSchema` annotation on a model getter (simplest for static schemas):**
   Annotate the column getter on the table's `M*` model class with `org.adempiere.base.annotation.JsonSchema` and place the schema file on the model bundle's classpath (for example, `MTab.getLayoutConfig()` and `MUserDefTab.getLayoutConfig()` use `@JsonSchema("tab-layout-config.v1.schema.json")`).
2. **`IJsonSchemaProvider` OSGi service (for dynamic schemas, overrides, or non-table identifiers):**
   Implement `org.adempiere.base.IJsonSchemaProvider` (`String getJsonSchema(String identifier)`) and register it as an OSGi service. `Core.getJsonSchema(identifier)` queries registered providers in descending `service.ranking` order before falling back to `@JsonSchema`.

Fields without a registered schema still get syntax highlighting, folding, formatting, and live JSON syntax linting in `WJsonEditorDialog`.

## Technical notes

- **Dynamic display & mandatory fields:** `CssGridTabpanelLayout.dynamicDisplay()` synchronizes field wrapper visibility with each `WEditor`, hides empty rows, sections, and tabs, switches to the first visible tab if the active tab becomes hidden, and automatically expands collapsed sections that contain mandatory unfilled fields.
- **Translation and 2Pack safety:** `AD_Field_v` and `AD_Field_vt` expose `AD_FieldGroup_UU` (`GridField.getFieldGroupUU()`). In JSON `fieldGroup` nodes, `fieldGroupUU` is matched first so layouts remain portable across languages and 2Pack imports.
- **Theme support:** Dedicated responsive stylesheets (`adtab-cssgrid.css.dsp`) are included in both `iceblue_c` and `breeze` themes using CSS Grid, `subgrid` with same-cascade fallback, and `@container` queries.
- **Mobile adaptation:** At narrow widths (`< 600px` or custom 1-column breakpoints), `spacer` nodes are automatically hidden and card/section padding is tightened. Tabs whose desktop JSON layout is too complex for phones can set `"mobileMode": "relational"` (fall back to relational CSS Grid field order on mobile) or `"mobileMode": "legacy"` (fall back to legacy Grid on mobile).
- **Backward compatibility:** Existing tabs remain on `GridTabpanelLayout` (`G`) by default, preserving `ADTabpanel.form` and `allCollapsibleGroups` for plugins that inspect those fields.
