---
sidebar_label: Create Jasper Report from Print Format
sidebar_position: 11
description: Generate JasperReports JRXML and compiled .jasper files from an iDempiere Print Format, and compile JRXML files via the OSGi console.
tags:
  - functional
  - technical
applies_to: ">=14"
last_reviewed: 2026-12-25
---

# Create jasper report from print format

**Goal:** Functional / Technical  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7273](https://idempiere.atlassian.net/browse/IDEMPIERE-7273)  
**Version:** iDempiere 14

## The problem

Print Formats are quick to configure in iDempiere, but when a report or business document requires custom layout control, pixel-accurate branding, or advanced formatting, teams typically rebuild the entire report from scratch in Jaspersoft Studio. Recreating SQL queries, subreports, localized labels, display lookups, grouping, and totals by hand is repetitive and error-prone.

## What changed

A new **Create Jasper Report from Print Format** process (`AD_PrintFormat_CreateJasper`) converts an existing `AD_PrintFormat` definition into ready-to-use JasperReports 6.21 `.jrxml` design file(s) and compiled `.jasper` binary file(s) bundled in a `.zip` archive. An OSGi Gogo console command (`jasper:compile`) is also available to compile `.jrxml` files directly from the server console using the same JasperReports 6.21 runtime.

The generated JRXML uses two built-in iDempiere JasperReports features so designs stay concise, portable across PostgreSQL and Oracle, and automatically localized at runtime without complex SQL join trees:

- **[`AD_Message` / `AD_Element` resource bundle (`MsgResourceBundle`)](/docs/new-features/v9/admessageadelement-resource-bundle-for-jasper-report):** Labels use `str("Key")` with Jaspersoft Studio-safe null fallbacks:

  ```java
  (str("C_BPartner_ID") != null ? str("C_BPartner_ID") : "Business Partner")
  ```

- **[iDempiere display/reference type lookup (`ColumnLookup`)](/docs/new-features/v9/use-idempiere-displayreference-type-in-jasper-report):** Declares the `COLUMN_LOOKUP` parameter (`java.util.function.BiFunction`) and resolves lookup, list, multi-select, Location, Account, Locator, PAttribute, YesNo, and Image columns cleanly:

  ```java
  ($F{C_BPartner_ID} != null ? ($P{COLUMN_LOOKUP} != null ? String.valueOf($P{COLUMN_LOOKUP}.apply("C_Order.C_BPartner_ID", $F{C_BPartner_ID})) : String.valueOf($F{C_BPartner_ID})) : null)
  ```

- **Native numeric and date formatting:** Numeric and date columns emit raw `$F{...}` and `$V{...}` expressions paired with native JasperReports `pattern` attributes (from `FormatPattern` or a `DisplayType` default), keeping Excel/CSV exports natively typed and avoiding per-cell lookup overhead on large tabular reports.

![Create Jasper Report from Print Format workflow](/img/docs/new-features/v14/create-jasper-from-print-format.png)

### Supported layouts and features

- **Tabular Print Formats (`IsForm = N`):**
  - Proportional column width estimation from `MaxWidth` or `DisplayType`/`FieldLength`, scaled to fit `AD_PrintPaper` `columnWidth`.
  - Stacked `BelowColumn` items rendered as collapsible floating detail rows (`isRemoveLineWhenBlank="true"`).
  - Grouping (`IsGroupBy` with optional `IsPageBreak`), report and group aggregates (`Sum`, `Mean`, `Count`, `Min`, `Max`), and `IsRunningTotal` column footers.
  - `MPrintTableFormat` fonts, colors, and header/footer rules, plus optional Standard Header/Footer (`Page X of Y`, client logo, title, and timestamp).
- **Form Print Formats (`IsForm = Y`):**
  - Maps `Header`, `Content`, and `Footer` areas to `pageHeader`, `detail`, and `pageFooter` bands, preserving absolute and relative positioning and `IsBreakPagePerRecord`.
  - Recursively converts included child Print Formats (`AD_PrintFormatChild_ID`) into separate subreport `.jrxml` and compiled `.jasper` files (with cycle detection) and forwards `COLUMN_LOOKUP`, `REPORT_RESOURCE_BUNDLE`, `REPORT_LOCALE`, `CURRENT_LANG`, `SUBREPORT_DIR`, `RESOURCE_DIR`, `AD_CLIENT_ID`, `AD_ORG_ID`, `AD_USER_ID`, `AD_ROLE_ID`, `AD_CLIENT_NAME`, `AD_ORG_NAME`, `AD_USER_NAME`, `AD_ROLE_NAME`, `HEADER_INFO`, `COPY_INFO`, `MULTI_PAGE_INFO`, and the parent join column.
  - Coalesces consecutive plain address/contact lines (such as greeting, name, contact, and location) and matching same-line document title runs (such as Document Type, Document No, and Date) so null fields or proportional labels do not leave unwanted gaps.
  - Preserves tab stops (`\t`, 30pt intervals matching `StringElement`) for aligned label-value blocks and suppresses `@*MultiPageInfo@` page numbers on single-page reports.
- **Specialized items:**
  - Shapes and lines (`Line`, `NormalRectangle`, `RoundRectangle` with `ArcDiameter`, `Oval`, filled or outlined).
  - Images from `AD_Image` or URL columns (`IsImageField`), attached files (`ImageIsAttached`), or `ImageURL` (bundling classpath/resource images such as `images/header-logo.png` into the `.zip` and supporting `@ColumnName@` placeholders).
  - Barcodes (`QRCode`, `Code128` variants, `Code39` variants, `EAN13`, `EAN128`, `UCC128`, `UPCA`, `PDF417`, `Codabar` / `NW7` / `2of7` / `Monarch` / `USD4`, `GTIN`, `SCC14`, `SSCC18`, `ShipmentIdentificationNumber`, and `USPS`), suppressing blank or null values.
  - `DisplayLogic` translated to `<printWhenExpression>`, and `@SQL=` script columns included in the generated query.
- **Database and Studio compatibility:**
  - Generates portable PostgreSQL/Oracle SQL (`WHERE t.<KeyCol> = $P{RECORD_ID}` or `$P{RECORD_UU}` for UUID-key Form reports, `WHERE t.<JoinCol> = $P{<JoinCol>}` for subreports, and `AD_Client_ID` plus role/org access predicates and `AD_ReportView.WhereClause`).
  - Compiles every generated `.jrxml` (main report and subreports) into a verified `.jasper` binary using `JasperCompilerUtil` and packages both into the downloaded `.zip`.
  - Uses Java 1.5-compatible, JDK-only expressions so designs compile cleanly both inside iDempiere `ReportStarter` and offline in Jaspersoft Studio.

## How to use it

### From the print format window

1. Open the **Print Format** window and navigate to the Print Format you want to convert (for example, `Invoice Header` or a tabular report).
2. Click the **Process** (gear) button in the toolbar and choose **Create Jasper Report from Print Format**.
3. Click **OK** in the process dialog (the **Print Format** parameter is automatically hidden because the current record is used).
4. Download the generated `.zip` archive containing the main `.jrxml` and compiled `.jasper` files, any child subreport `.jrxml` and `.jasper` files, and any bundled image resources.

### From the menu

1. Open **System Admin → General Rules → Printing → Create Jasper Report from Print Format**.
2. Select the target **Print Format** and click **OK**.
3. Download the generated `.zip` bundle.

### Using the generated files in iDempiere or Jaspersoft studio

- **In iDempiere:** Attach the compiled `.jasper` files (or `.jrxml` source files) and any bundled images directly to a Jasper `AD_Process` (for example, `attachment:Invoice_Header.jasper` or `attachment:Invoice_Header.jrxml`). Including the pre-compiled `.jasper` files avoids first-run compilation overhead while keeping the `.jrxml` files available for editing.
- **In Jaspersoft Studio:** Open the `.jrxml` files to refine styling, spacing, or expressions. If you pre-compile `.jasper` files externally, use Jaspersoft Studio 6.21.x (matching iDempiere's JasperReports 6.21.0 runtime) rather than Studio 7.x, or compile them directly on the server with the `jasper:compile` OSGi console command below.

### Compiling JRXML via the OSGi console

To compile any `.jrxml` file into a verified `.jasper` binary using iDempiere's bundled JasperReports 6.21.0 compiler, connect to the OSGi console and run `jasper:compile`:

```text
osgi> jasper:compile
Usage: jasper:compile <jrxmlPath> [outputPath]

osgi> jasper:compile /path/to/Invoice_Header.jrxml
Compiled /path/to/Invoice_Header.jrxml -> /path/to/Invoice_Header.jasper (report: Invoice_Header)

osgi> jasper:compile /path/to/Invoice_Header.jrxml /path/to/output-dir
Compiled /path/to/Invoice_Header.jrxml -> /path/to/output-dir/Invoice_Header.jasper (report: Invoice_Header)
```

When `outputPath` is omitted, the compiled `.jasper` file is written next to the source `.jrxml`. When `outputPath` is an existing directory, the `.jasper` file is written inside that directory with the source file's base name.

## Technical notes

Implemented in `org.adempiere.report.jasper`:

- `org.adempiere.report.jasper.PrintFormatJasperProcess`: `SvrProcess` entry point registered in `ProcessFactory`. Resolves `AD_PrintFormat_ID` from parameter or `getRecord_ID()`, checks tenant and role table access, compiles and bundles `.jrxml` and `.jasper` files into a `.zip` archive, downloads the result via `processUI.download(file)`, and sets `ProcessInfo.setExportFile(file)` for headless/programmatic callers.
- `org.adempiere.report.jasper.PrintFormatToJasperConverter`: Reusable converter API (`convert(ctx, format, trxName)` and `buildJasperDesign(ctx, format, trxName)`) returning a `ConversionResult` with the main JRXML, subreport JRXML map, resource bytes, `writeOutputFile(targetDir)`, and `writeCompiledOutputFile(targetDir)`.
- `org.adempiere.report.jasper.PrintFormatQueryBuilder`: Builds portable SQL `<queryString>`, `<field>` definitions, `GROUP BY`, and `ORDER BY` clauses from `MPrintFormat` and `AD_ReportView`.
- `org.adempiere.report.jasper.PrintFormatExpressionBuilder`: Generates Java 1.5-compatible `str(...)`, `$P{COLUMN_LOOKUP}`, coalesced block, and `<printWhenExpression>` expressions.
- `org.adempiere.report.jasper.JasperCompilerUtil`: Shared utility configuring iDempiere's `JasperReportsContext`, compiling `.jrxml` files to verified `.jasper` binaries (also used by `ReportStarter`), and formatting `JRException` compile errors.
- `org.adempiere.report.jasper.JasperCommand`: OSGi Declarative Services Gogo console command (`OSGI-INF/org.adempiere.report.jasper.JasperCommand.xml`) registered with `osgi.command.scope=jasper` and `osgi.command.function=compile`.

Integration tests are in `org.idempiere.test.jasper.PrintFormatToJasperTest` and `org.idempiere.test.jasper.JasperCompilerTest`, covering Form + subreport conversion and execution, `Invoice Header` and `Shipment Header` layout/barcodes/images, Tabular grouping/aggregates, specialized elements, display logic, `AD_PrintFormat` access checks, `.jasper` compilation in `.zip` exports, `JasperCompilerUtil`, and `JasperCommand` OSGi registration.

## Migration impact

Migration script `migration/iD14/{postgresql,oracle}/202612232201_IDEMPIERE-7273.sql` adds:

- `AD_Process`: `AD_PrintFormat_CreateJasper` (*Create Jasper Report from Print Format*)
- `AD_Process_Para`: `AD_PrintFormat_ID` (with `DisplayLogic = @_TabInfo_Record_ID:0@=0`)
- `AD_ToolBarButton`: `CreateJasperFromPrintFormat` on the `Print Format` tab (`AD_Tab_ID = 425`)
- `AD_Menu` & `AD_TreeNodeMM`: *Create Jasper Report from Print Format* under *Printing*
- `AD_Message`: `PrintFormatRequired` and `JasperDesignCreated`

## Related tickets

- [IDEMPIERE-7273](https://idempiere.atlassian.net/browse/IDEMPIERE-7273)
