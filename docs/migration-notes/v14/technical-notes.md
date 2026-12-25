---
sidebar_label: "Technical notes"
sidebar_position: 1
description: "Technical migration notes for upgrading to iDempiere 14."
tags: [features, migration, installation, development, developer-documentation, reference, v14, breaking-change, architecture, configuration]
---

# Migration notes - iDempiere 14 (technical)

:::info
iDempiere 14 has not been released yet. It is currently known as "master" and these notes may change before final release.
:::

## WebSocket as default server push in ZK Web UI

The default server push mechanism in r14 has been set to WebSocket.

WebSocket improves performance and reduces overhead in standard environments.

However, if WebSocket fails or is not a fit for your environment, you can switch to Atmosphere.

:::tip
To use Atmosphere, add the following to "Java Options" when running iDempiere setup: `-Dorg.idempiere.ui.zk.serverpush=atmosphere`.

To use WebSocket explicitly, use `-Dorg.idempiere.ui.zk.serverpush=websocket`, or simply don't set it at all, since it is the default.
:::

## SOAP Web Services extracted from core

The SOAP Web Services bundle (`org.idempiere.webservice`) has been removed from iDempiere core and is now distributed as a separate optional plugin, hosted at [idempiere-soap-webservices](https://github.com/idempiere/idempiere-soap-webservices).

### Required action for implementations using SOAP Web Services

After upgrading to this release, the SOAP endpoints (`ModelADService`, `CompositeService`) will no longer be available until the plugin is explicitly installed via the Extension Manager.

To restore SOAP Web Services functionality:

1. Open the Extension Manager in iDempiere.
2. Install the "iDempiere SOAP Web Services (ADInterface)" extension.

No action is required for implementations that use only the REST API.

:::warning
If your custom plugin depends on SOAP web service classes (for example, classes inside `org.idempiere.webservice.*`), you must update your plugin's dependency declaration in `MANIFEST.MF` to reference the new standalone bundle instead of core. Failing to do so results in compilation errors when building against this release.
:::

This change reduces the core footprint by removing the Apache CXF framework and related WSDL libraries from base installations.

See [SOAP Web Services Plugin](/docs/new-features/v14/soap-web-services-plugin) for full details.

## Accounting implementation classes moved to org.idempiere.acct

The accounting implementation classes (document posting logic, `Doc_*` classes, accounting schema handling) have been extracted from iDempiere core into a dedicated bundle: `org.idempiere.acct`.

See [Accounting Plugin](/docs/new-features/v14/accounting-plugin) for details and impact.

## Model generator command line

The command line of the model generator is stricter. A few calls that used to run now fail with exit code 1, and the last output line is always `result: ok`, `result: refused`, `result: error` or `result: differs`. The positional form still produces the same files.

Scripts and builds that call the model generator from the command line are affected:

- A call with a core package (`org.compiere.*` or `org.adempiere.*`) and a column entity type other than `D` is refused, because it writes plug-in columns into core files.
- A call that mixes a named argument (`--...`) into positional arguments is refused.
- A wrong number of positional arguments prints the error and the usage and exits with 1. Before, it printed one usage line and returned.
- A table in a comma-separated table list that matches nothing is refused.
- Some other risky combinations, for example a system entity type for the tables without a column entity type, now print a `WARNING` line in the positional form.

Check the exit code of the scripts that call the generator. See [Model generator for custom columns](/docs/new-features/v14/model-generator-custom-columns) for the new named arguments.

## Workflow editor: NetBeans Visual Library removed

The Workflow Editor and Workflow Panel now render workflow graphs client-side as SVG (`org.idempiere.wfgraph`, loaded on demand via ZK) instead of generating server-side images with the NetBeans Visual Library (`IDEMPIERE-7097`).

### Removed libraries and OSGi exports

The following embedded libraries and OSGi package exports have been removed from `org.adempiere.ui`:

- Embedded JARs: `lib/org-netbeans-api-visual.jar`, `lib/org-openide-util.jar`, `lib/org-openide-util-lookup.jar`
- Exported packages: `org.netbeans.api.visual.action`, `org.netbeans.api.visual.anchor`, `org.netbeans.api.visual.border`, `org.netbeans.api.visual.graph`, `org.netbeans.api.visual.graph.layout`, `org.netbeans.api.visual.layout`, `org.netbeans.api.visual.model`, `org.netbeans.api.visual.router`, `org.netbeans.api.visual.widget`

### Removed and changed classes

- **Removed (`org.adempiere.ui`)**: `org.compiere.apps.wf.WorkflowGraphScene`, `org.compiere.apps.wf.MultilineLabelWidget`
- **Changed (`org.adempiere.ui`)**:
  - `org.compiere.apps.wf.WFGraphLayout` is now a pure geometry helper class (`private` constructor, static helpers `nodeLocation`, `nodeBounds`, `canvasSize`, `columnAt`, `rowAt`) and no longer extends `org.netbeans.api.visual.graph.layout.GraphLayout`.
  - `org.compiere.apps.wf.WFNodeWidget` is now a pure model POJO with constructor `WFNodeWidget(MWFNode)` and no longer extends `org.netbeans.api.visual.widget.Widget`.
- **Changed (`org.adempiere.ui.zk`)**:
  - `org.adempiere.webui.apps.wf.WFNodeContainer` removed `validate(Graphics2D)`, `paint(Graphics2D)`, and `getGraphScene()`; use `load(MWorkflow, boolean)` and `toJson()` with `WWorkflowGraph`.
  - `org.adempiere.webui.apps.wf.WFEditor` removed `protected void showNodeMenu(Component)` (context menus are now handled client-side via `WWorkflowGraph.ON_MENU_ACTION` and `runNodeAction` / `runEdgeAction`).

:::warning
Plugins that import `org.netbeans.api.visual.*` packages or extend/call the removed `WorkflowGraphScene`, `MultilineLabelWidget`, `WFGraphLayout`, `WFNodeWidget`, `WFNodeContainer`, or `WFEditor.showNodeMenu` APIs must be updated to use `WWorkflowGraph` / `WFNodeContainer#toJson()`, or bundle the NetBeans Visual Library JARs themselves.
:::
