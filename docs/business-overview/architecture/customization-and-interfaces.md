---
sidebar_position: 6
description: "How to tailor iDempiere 14 with the Application Dictionary, preferences, rules and plug-ins, and how it connects to other systems."
tags: [functional, architecture]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Customization and interfaces

This page shows the ways to tailor iDempiere, from settings any user can change to plug-ins written in Java, and how iDempiere connects to other systems. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

Choose the lightest option that solves the need, because it is the easiest to keep through upgrades.

| Need | Option | Skills |
| --- | --- | --- |
| Defaults, shortcuts, terminology, help texts | [Preferences and settings](#preferences-and-settings) | User or administrator |
| New tables, windows, fields, reports | [Application Dictionary](#application-dictionary) | Administrator, no code |
| Field logic and validation without Java | [Rules and scripts](#rules-and-scripts) | SQL or a scripting language |
| New business logic, forms, integrations | [Plug-ins](#plug-ins) | Java developer |
| Move changes between systems | [2Pack](#moving-changes-between-systems) | Administrator |

## Application Dictionary

The Application Dictionary is at the meta-data layer, and knows how to access data and how data is related. It contains definitions of a data entity (type, validation, etc.), how it is displayed (label on screens and reports, help, display sequence and position relative to other fields), and the display rules. Security and access rules are also maintained here. The dictionary is 'active', meaning it is used at runtime and context sensitive. For example: it 'knows' that an over-the-counter sale does not have a payment term and does not display it. If the user changes the transaction type to a standard order, a payment term becomes a mandatory part of the transaction.

The Application Dictionary is user-extensible. Authorized users can add new tables, new windows and additional fields to existing windows. All added items can be listed and reported using the standard reporting functionality available throughout the whole application. See [Creating a new window](../../basic-development/creating-windows.md).

## Preferences and settings

Without changing the dictionary, iDempiere provides these customization capabilities:

- Preferences allow default and preselected choices
  - Login preferences: Tenant, Organization, Role, Language and Warehouse
  - User defined preferences, like specific transaction types
- Favorites save any menu entry (Window, Process, Report) as a short-cut. See [Window handling](../../basic-functional/window-handling.md).
- Terminology can be changed. Examples are: if users don't have 'Products', but 'Items' or if 'Organization' is called 'Branch', etc.
- Help Text can be modified and extended to provide hints and help texts.
- System-wide behaviour is controlled by keys in the [System Configurator](../../basic-development/system-configurator.md).

Customizations are definable on different levels:

- System or implementation wide
- Window, where appropriate (e.g., for preferences)
- Tenant
- Organization
- Specific User

<div className="diagram">

![Customization levels from more general to more specific: System, Window, Tenant, Organization and User. More specific levels override the levels to their left.](/img/docs/business-overview/customization-levels.svg)

</div>

More specific levels overwrite the settings of more general levels.

<!-- TODO: verify — confirm the login preference fields and add the per-user window and grid customization of the ZK Web UI. -->

## Rules and scripts

Logic can be added without writing a plug-in:

- **Rules** (window Rule) hold SQL or scripts that use the JSR 223 scripting API. They can run as a callout, as a process, or on model events (table, document and login events).
- **Field Event Rules** define "when this field changes, do that" logic in the Application Dictionary. It is an available plug-in. See [Field Event Rules](../../available-plugins/field-event-rules.md).
- **Scripts during 2Pack installation** run shell or JSR 223 scripts when a package is installed. See [Run script with 2Pack](../../basic-development/2pack/run-script-with-2pack.mdx).

## Plug-ins

Larger extensions are built as OSGi plug-ins, so the core stays unchanged and the extension survives upgrades. See [Developing plug-ins without affecting the core](../../basic-development/plugin-development/developing-plugins.md).

| To | Use | Page |
| --- | --- | --- |
| React to a field change in a window | Callout | [Plug-in callouts](../../basic-development/plugin-development/plugin-callouts.md) |
| Validate or change data on save or on document actions | Event handler | [Plug-in event handlers](../../basic-development/plugin-development/plugin-eventhandler.md) |
| Run a task from a menu, a button or the scheduler | Process | [Plug-in processes](../../basic-development/plugin-development/plugin-process.md) |
| Build a custom screen | Form | [Plug-in forms](../../basic-development/plugin-development/plugin-forms.md) |
| Provide custom model classes | Model factory | [IModelFactory](../../basic-development/plugin-development/plugin-modelfactory.md) |
| Change the accounting of a document | Document factory | [IDocFactory](../../basic-development/plugin-development/plugin-doc-factory.md) |
| Calculate tax, prices or credit in a different way | Tax provider, product pricing, credit manager | [Tax provider](../../basic-development/plugin-development/plugin-tax-provider-factory.md), [Product pricing](../../basic-development/plugin-development/plugin-product-pricing.md), [Credit manager](../../basic-development/plugin-development/plugin-credit-manager-factory.md) |
| Add field editors, dashboard panels or themes | Web UI extensions | [Editors](../../basic-development/plugin-development/plugin-editor-factory.md), [Dashboard panels](../../basic-development/plugin-development/plugin-dashboard-panels.md), [Themes](../../basic-development/plugin-development/plugin-webui-themes.md) |

From iDempiere 14, plug-ins are installed, updated, disabled and removed with Extension Management, from the iDempiere Extension Registry or another repository. See [Extension management](../../new-features/v14/extension-management.md) and [Distributing and installing plug-ins](../../basic-development/plugin-development/distributing-plugins.md).

## Moving changes between systems

A 2Pack exports Application Dictionary objects, configuration and data from one system and imports them into another, for example from test to production. Plug-ins use 2Packs to install their dictionary changes. See [What is a 2Pack](../../basic-development/2pack/what-is-2pack.md) and [Using 2Pack](../../basic-development/2pack/packin-packout-guide.md).

## Interfaces

### REST and SOAP APIs

External systems read and write iDempiere data through the REST API, which is available as a plug-in. SOAP web services are an optional plug-in from iDempiere 14. See [SOAP web services plugin](../../new-features/v14/soap-web-services-plugin.md).

<!-- TODO: verify — link the REST API documentation. -->

### Report views

If the internal reporting facilities are not sufficient, third party SQL based tools can read the database. iDempiere provides report views which resolve foreign key references and are therefore 'ready to use', so less knowledge of the data model is needed.

### Data export

Reports and window data can be exported to formats such as PDF, HTML, Excel and CSV.

<!-- TODO: verify — list the export formats of the report viewer in iDempiere 14. -->

### Data import

iDempiere imports data from files with predefined or user defined import formats, into import tables that are then validated and processed. Bank statements can be loaded from electronic files.

<!-- TODO: verify — name the import windows (Import File Loader, Import Format, CSV import) and the supported bank statement formats. -->

## Related pages

- [Technical overview](./technical-overview.md)
- [Developing plug-ins without affecting the core](../../basic-development/plugin-development/developing-plugins.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
