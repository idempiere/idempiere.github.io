---
sidebar_label: Workflow Editor Overhaul
sidebar_position: 10
description: Client-side SVG rendering, drag-and-drop transitions, layered auto-layout, role-based editing, and touch-friendly controls for the Workflow Editor.
tags:
  - user-experience
  - workflow
applies_to: ">=14"
last_reviewed: 2026-12-25
---

# Workflow editor overhaul

**Goal:** User Experience  
**Developer:** Markus Bozem, [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7097](https://idempiere.atlassian.net/browse/IDEMPIERE-7097)  
**Version:** iDempiere 14

## The problem

Previously, the **Workflow Editor** and read-only **Workflow Panel** generated raster bitmap images on the server using the legacy NetBeans Visual Library and laid out editable cells inside an HTML table. This led to several usability and maintenance limitations:

- Diagrams looked blurry on high-DPI displays and had no interactive zoom or fit-to-width controls.
- Creating transitions, inspecting conditions, and tracing connections across overlapping arrows required opening multiple dialogs or zooming into dictionary windows.
- Context menus relied on right-clicking, making the editor difficult to use on tablets and mobile devices.
- There was no visual distinction between editable and read-only (locked) nodes in multi-tenant setups, no way to unpin a node back to automatic placement, and no one-click way to arrange a messy workflow graph.
- Bundling the NetBeans Visual Library JARs added obsolete dependencies to `org.adempiere.ui`.

## What changed

The Workflow Editor (`WFEditor`) and read-only Workflow Panel (`WFPanel`) now render workflow graphs entirely on the client as crisp vector SVG using a dedicated, lazy-loaded ZK JavaScript module (`org.idempiere.wfgraph`).

### Crisp SVG rendering, zoom, and transition highlighting

- **Vector cards and orthogonal routing:** Nodes render as sharp SVG cards showing the configured node image (`AD_Image_ID`) or action glyph, title, description, and action label. Transitions use orthogonal routing with automatic gutter widening when multiple edges share a channel.
- **Interactive zoom controls:** Both the Workflow Editor and Workflow Panel provide toolbar controls for **Zoom out** (`−`), zoom percentage display, **Zoom in** (`+`), **Fit to width**, and **Actual size** (`1:1`), plus `Ctrl`/`Cmd` + mouse wheel zooming. Mobile viewports consolidate zoom actions into a compact menu and automatically fit wide graphs to the screen width.
- **Hover highlighting and transition metadata:** Pointing at a transition highlights the arrow along with its source and target nodes. Transitions display sequence badges (`SeqNo`), `s` badges for **Standard User Workflow** transitions, description chips, and condition count badges with translated condition tooltips.

![Highlighting the source and target nodes of a transition](/img/docs/new-features/v14/workflow-editor/highlight-transition.png)

### Role-based editing and multi-tenant support

Editability is checked against the current role's table update access (`MRole.canUpdate(...)`) for both workflow nodes and transitions:

- **Editable nodes:** Nodes the current role can update render as crisp white cards that can be dragged, pinned/unpinned, edited, or deleted.

![System workflow nodes opened in the System tenant (editable)](/img/docs/new-features/v14/workflow-editor/system-node-editable.png)

- **Read-only (locked) nodes:** When viewing a System workflow from a regular tenant (or any node/transition without update permission), non-editable nodes appear grayed out and cannot be dragged or deleted. Their **Properties** dialog opens in read-only mode, and the **Auto layout** toolbar button is disabled when no nodes are editable.

![System workflow nodes opened in a regular tenant (read-only)](/img/docs/new-features/v14/workflow-editor/system-node-readonly.png)

- **Extending System workflows in a tenant:** Tenants can add their own editable nodes alongside grayed-out System nodes and start new transitions from a System node (or from their own tenant nodes) to extend a standard workflow without modifying System records.

![Read-only System nodes alongside an editable tenant node with connection port visible](/img/docs/new-features/v14/workflow-editor/mixed-system-tenant-nodes.png)

### Drag-to-connect transitions and drag-to-move nodes

- **Move nodes by dragging:** Drag any editable node card directly onto an empty grid cell (or onto an unpinned node's cell) to persist its new `XPosition` and `YPosition`.
- **Connect nodes by dragging:** Hover over any node (including locked System nodes in a tenant) to reveal the blue connection port on its right edge, then drag the dashed line to a target node—or drag out and back onto the same node to create a self-loop. On touch devices, connection ports remain visible with an enlarged touch halo.

![Dragging a dashed connection line from the right-edge port to a target node](/img/docs/new-features/v14/workflow-editor/link-node-1-drag.png)

![Transition arrow added after dropping onto the target node](/img/docs/new-features/v14/workflow-editor/link-node-2-added.png)

### Click-based menus, pin/unpin, and immediate save

- **Node action menu (`⋮`):** Every node card has a dedicated three-dot menu icon in its top-right corner with **Zoom**, **Properties**, **Pin position** / **Unpin position**, and **Delete node** (for editable nodes). Double-clicking a node card opens **Properties** directly.
- **Transition action menu:** Clicking a transition line, sequence badge, or label chip opens **Zoom**, **Properties**, and **Delete line** (for editable transitions).
- **Pin and unpin positions:** Dragging a node or selecting **Pin position** saves its current `(XPosition, YPosition)` so it stays fixed and reserves its grid cell. Selecting **Unpin position** (or unchecking **Pinned position** in Properties) resets `XPosition` and `YPosition` to `0` so the node returns to automatic grid placement.
- **Safe deletion & immediate persistence:** Deleting a node or transition prompts for confirmation and displays any deletion error returned by the model. Because edits save immediately, the legacy footer `ConfirmPanel` (OK/Cancel) has been removed so **Cancel** no longer misleads users into thinking changes were discarded.

### Layered auto-layout

A new **Auto layout** toolbar button automatically arranges all editable nodes in the loaded workflow into a left-to-right layered grid:

1. Breaks cycles and self-loops starting from the workflow's start node so the start node stays in column `1`.
2. Assigns columns by longest-path depth (wrapping within `5` grid columns so graphs fit standard viewports) and orders parallel branches by predecessor alignment and transition `SeqNo` to reduce crossings.
3. Leaves locked (non-editable) nodes in place and routes editable nodes around them without overlap, placing disconnected nodes neatly below.
4. Uses 2-cell spacing (`col` and `row` step of `2`) for Document Process and labeled/conditional workflows so transition descriptions and badges stay untruncated, and compact 1-cell spacing for simple General workflows.

![Auto layout toolbar button on Process_Shipment before arranging](/img/docs/new-features/v14/workflow-editor/auto-layout-1-toolbar.png)

![Confirmation dialog before overwriting saved node positions](/img/docs/new-features/v14/workflow-editor/auto-layout-2-confirm.png)

![Process_Shipment arranged left-to-right after running Auto layout](/img/docs/new-features/v14/workflow-editor/auto-layout-3-result.png)

## How to use it

1. Open **Workflow Editor** from the menu and choose a workflow from the dropdown.
2. **Move a node:** Drag an editable node card to another grid cell.
3. **Create a transition:** Hover over a source node to reveal the blue dot on its right border, then drag it onto the target node.
4. **Edit, zoom, pin/unpin, or delete:** Click the `⋮` button on a node card (or double-click the card for **Properties**), or click any transition arrow, sequence badge, or label chip.
5. **Auto-arrange a workflow:** Click the **Auto layout** icon in the toolbar and confirm the prompt to compute and save a clean layered grid layout for all editable nodes.
6. **Zoom and navigate:** Use the toolbar zoom controls (`−`, `+`, Fit to width, `1:1`) or `Ctrl`/`Cmd` + scroll wheel. On keyboard, focus a node and press `Enter`/`Space` to open its menu or `Delete`/`Backspace` to delete an editable node.

## Technical notes

- **Client-side renderer (`org.adempiere.ui.zk`):**
  - `org.adempiere.webui.apps.wf.WWorkflowGraph`: ZK component that sends the JSON graph model and localized labels to `idempiere.wfgraph.render(...)` and serves configured node `MImage` icons via component-scoped dynamic media URLs.
  - `web/js/org/idempiere/wfgraph/wfgraph.js` (`org.idempiere.wfgraph` package in `lang-addon.xml` and `zk.wpd`): Loaded lazily via `zk.load('org.idempiere.wfgraph', ...)` only when a workflow graph is displayed. Handles SVG rendering, orthogonal routing, gutter widening, pointer drag/connect gestures (mouse and touch), hover highlighting, and floating menus.
- **Server-side layout and editor (`org.adempiere.ui.zk` & `org.adempiere.ui`):**
  - `WFNodeContainer`: Pure Java grid model exposing `load(MWorkflow, boolean)`, `toJson()`, and `computeAutoLayout(Set<Integer>)`.
  - `WFEditor` & `WFPopupItem`: Role-based edit/transition authorization (`canEditNode`, `canEditTransition`, `canAddTransition`), pin/unpin helpers, atomic `Trx.run` auto-layout persistence, and read-only Properties dialogs for locked nodes/transitions.
  - `WFPanel`: Uses `WWorkflowGraph` in read-only mode with toolbar zoom controls.
  - `WFGraphLayout` and `WFNodeWidget` in `org.adempiere.ui` are now lightweight geometry/model classes with no NetBeans Visual Library dependencies.
- **Application Dictionary messages:** Adds `AD_Message` entries `ZoomOut`, `ZoomIn`, `FitToWidth`, `ActualSize`, `WFGraphHint`, `NoWorkflowNodes`, `WFPinPosition`, `WFUnpinPosition`, `WFPinnedPosition`, `WFStdUserWorkflowOnly`, `WFAutoLayout`, and `WFAutoLayoutConfirm`.
- **Unit tests:** `org.idempiere.test.ui.WFNodeContainerTest` covers layout geometry, pin/collision detection, role-based editability in JSON, condition tooltips, and layered auto-layout (branching, cycles, locked nodes, wrapping, and Document Process wide spacing).

## Migration impact

- **Database migrations:** Apply the `iD14` migration scripts `202612251137_IDEMPIERE-7097.sql` and `202612251704_IDEMPIERE-7097.sql` (PostgreSQL and Oracle) to add the new `AD_Message` records.
- **Breaking changes for plugins:** The NetBeans Visual Library JARs (`org-netbeans-api-visual`, `org-openide-util`, `org-openide-util-lookup`) and their OSGi exports have been removed from `org.adempiere.ui`, and `WorkflowGraphScene`, `MultilineLabelWidget`, and several `WFGraphLayout` / `WFNodeWidget` / `WFNodeContainer` / `WFEditor` methods were removed or changed. See [Technical notes — Workflow editor: NetBeans Visual Library removed](/docs/migration-notes/v14/technical-notes#workflow-editor-netbeans-visual-library-removed) for full upgrade details.

## Related tickets

- [IDEMPIERE-7097](https://idempiere.atlassian.net/browse/IDEMPIERE-7097)
