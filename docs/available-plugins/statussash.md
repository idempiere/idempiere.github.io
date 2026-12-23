---
sidebar_position: 4
description: StatusSash shows the document status of the current record as a colored diagonal sash in the corner of every window tab.
tags: [user-experience]
applies_to: "11"
last_reviewed: 2026-12-23
---
# StatusSash

StatusSash shows the document status of the current record as a stitched diagonal sash in the corner of the window tab, so users see at a glance whether a document is Drafted, Completed or Voided. Applies to iDempiere 11.

:::info

This plug-in is tested on iDempiere 11 only. It may also work on newer or older versions, but this is not confirmed yet. Feedback from other versions is welcome.

:::

- **Maintainer:** <!-- TODO: your name - your company -->
- **Status:** Beta, tested on iDempiere 11 only
- **License:** GPLv2
- **Sources:** [GitHub](https://github.com/rusliraffasya/idempiere-statussash)
- **Supported versions:** iDempiere 11
- **Dependencies:** None

## What you can do with it

- See the document status on every window or tab that has a `DocStatus` column, including custom tables.
- See the sash change when you move between records or run Complete, Void, Close or Reverse.
- Read the status in the login language. The text comes from the DocStatus reference list.
- See an "Inactive" sash on windows without a document status when the record is not active.
- Change colors, position, opacity and stitching in the System Configurator.

![StatusSash preview with a diagonal document status sash in the corner of a window](https://raw.githubusercontent.com/rusliraffasya/idempiere-statussash/main/statussash-preview.png)

## Install

1. Download `idempiere.statussash_<version>.jar` from the sources link.
2. Open the Apache Felix web console at `https://<server>:8443/osgi/system/console/bundles`.
3. Click **Install/Update...**, select **Start Bundle**, choose the JAR file and click **Install or Update**.
4. Check that the bundle `idempiere.statussash` is **Active**.
5. Log in again, or reload the browser page.

The plug-in does not write to the database. It adds no tables, columns, windows or Application Dictionary records. To remove it, stop or uninstall the bundle in the Felix console. This stops new tabs from getting a sash, but tabs that are already open keep their sash and listeners. Ask users to close the open windows or log in again after you remove the bundle.

## Configure

All settings are optional. Without a record, the default applies. Create the records in the System Configurator window with the System Tenant.

| Key | Default | Level | What it does |
| --- | --- | --- | --- |
| `STATUSSASH_ENABLED` | `Y` | System | `N` turns the sash off. |
| `STATUSSASH_POSITION` | `right` | System | `left` puts the sash in the top-left corner. |
| `STATUSSASH_INACTIVE` | `Y` | System | Shows an "Inactive" sash for inactive records. |
| `STATUSSASH_STITCH` | `Y` | System | Draws stitched edges on the sash. |
| `STATUSSASH_STITCH_COLOR` | `rgba(255,255,255,.75)` | System | Color of the stitches. |
| `STATUSSASH_OPACITY` | `0.92` | System | Opacity of the sash, from 0.1 to 1. |
| `STATUSSASH_TEXT_COLOR` | `#ffffff` | System | Color of the text. |
| `STATUSSASH_COLOR_<code>` | See below | System | Color for one document status, for example `STATUSSASH_COLOR_CO`. |
| `STATUSSASH_COLOR_UNKNOWN` | `#6a6d70` | System | Color for a status value that is not a two-letter code. A custom two-letter code, such as `ZZ`, gets no color rule and does not use this fallback. |
| `STATUSSASH_COLOR_INACTIVE` | `#354a5f` | System | Color of the "Inactive" sash. |

Default colors per document status:

| Document status | Default color |
| --- | --- |
| Drafted (`DR`) | `#6a6d70` |
| In Progress (`IP`) | `#e76500` |
| Completed (`CO`) | `#107c41` |
| Closed (`CL`) | `#354a5f` |
| Voided (`VO`) | `#c43e1c` |
| Reversed (`RE`) | `#c43e1c` |
| Not Approved (`NA`) | `#c43e1c` |
| Approved (`AP`) | `#038387` |
| Waiting Confirmation (`WC`) | `#7719aa` |
| Waiting Payment (`WP`) | `#7719aa` |
| Invalid (`IN`) | `#b8860b` |

Changes apply on the next record navigation. Run **Cache Reset** or log in again if a value does not take effect.

## Use it

1. Open a document window, for example Sales Order.
2. Select a record. The sash in the corner shows its document status.
3. Complete or void the document. The sash changes color and text.

The sash floats over the form. It ignores clicks and does not move any field.

## Limitations

- Tested on iDempiere 11 only.
- Colors are set per document status, not per document type.

## Related pages

- [System Configurator](/docs/basic-development/system-configurator)
