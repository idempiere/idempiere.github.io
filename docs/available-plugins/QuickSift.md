---
sidebar_position: 3
description: QuickSift adds a per-column search row, AX-style filter syntax, a Quick Find button and a right-click menu to window grids.
tags: [user-experience]
applies_to: "11"
last_reviewed: 2026-12-23
---
# QuickSift

QuickSift helps users find records faster in window grids: a search row below the column headers, a Quick Find toolbar button, AX-style filter syntax and a right-click menu on grid cells. Applies to iDempiere 11.

:::info

This plug-in is tested on iDempiere 11 only. It may also work on newer or older versions, but this is not confirmed yet. Feedback from other versions is welcome.

:::

- **Maintainer:** Rusli
- **Status:** Beta, tested on iDempiere 11 only
- **License:** GPLv2
- **Sources:** [GitHub](https://github.com/rusliraffasya/QuickSift-iDempiere)
- **Supported versions:** iDempiere 11
- **Dependencies:** None

## What you can do with it

- Type in a search row below the column headers of every window grid. The search runs against the database, so it covers all records and not only the visible page.
- Use filter syntax such as ranges, lists, wildcards and period keywords (`01/12/2026..31/12/2026`, `SO-101,SO-105`, `thismonth`).
- Open the Quick Find dialog from the toolbar to filter by all columns or by one column.
- Save a set of filters as a favorite and apply it again later.
- Right-click a grid cell to filter by its value, exclude it, open the referenced record or copy the value.
- See the number of records and the totals of amount and quantity columns below the grid.

![Sales Order grid with the QuickSift search row and filter examples for Document No and Date Ordered](https://raw.githubusercontent.com/rusliraffasya/QuickSift-iDempiere/main/quicksift-search-row.png)

## Install

1. Download `idempiere.quicksift_<version>.jar` from the sources link.
2. Open the Apache Felix web console at `https://<server>:8443/osgi/system/console/bundles`.
3. Click **Install/Update...**, select **Start Bundle**, choose the JAR file and click **Install or Update**.
4. Check that the bundle `idempiere.quicksift` is **Active**.
5. Run **Cache Reset** or restart the server, then log in again.

On start, the plug-in creates one record in the Toolbar Button window (name `QuickFind`) and one message for its tooltip. It does not change any other table and adds no columns.

To remove it, stop or uninstall the bundle in the Felix console. Tabs that are already open keep their search row until users close the window or log in again. The `QuickFind` record in the Toolbar Button window stays. Deactivate it so the button no longer shows. If you install the plug-in again later, it finds this record and leaves it inactive. Activate the `QuickFind` record again in the Toolbar Button window to bring the button back.

## Configure

All settings are optional. Without a record, the default applies.

| Key | Default | Level | What it does |
| --- | --- | --- | --- |
| `QUICKSIFT_GRID_SEARCH` | `Y` | System | Shows the search row below the grid column headers. |
| `QUICKSIFT_DETAIL_TABS` | `Y` | System | Also shows the search row on detail tabs. `N` limits it to header tabs. |
| `QUICKSIFT_SEARCH_ON_LEAVE` | `Y` | System | Searches when the user leaves a search box. `N` searches on Enter only. |
| `QUICKSIFT_CONTEXT_MENU` | `Y` | System | Turns the right-click menu on grid cells on or off. |
| `QUICKSIFT_TOTALS` | `Y` | System | Shows the record count and column totals below the grid. |
| `QUICKSIFT_SHORTCUTS` | `Y` | System | Turns the keyboard shortcuts Ctrl+Shift+F and Ctrl+Shift+X on or off. |

To hide the Quick Find button, deactivate the `QuickFind` record in the Toolbar Button window, or remove it for a role in Role => Toolbar Access.

## Use it

### Search in the grid

1. Open a window, for example Sales Order, and switch to the grid view.
2. Type a value in the **Search...** box of a column and press Enter.
3. To remove all filters, click the **✕** button at the start of the search row.

When several boxes have a value, a record must match all of them. Text matches when the column contains the value. Lookup columns, such as Business Partner or Product, match on the displayed name.

### Filter syntax

| Syntax | Meaning | Example |
| --- | --- | --- |
| `a..b` | Range | `01/12/2026..31/12/2026`, `SO-100..SO-200`, `100..500` |
| `a..` or `..b` | From or up to | `01/12/2026..` |
| `a,b,c` | List of exact values | `SO-101,SO-105,SO-110` |
| `!a` | Not | `!SO-101` |
| `>a`, `>=a`, `<a`, `<=a` | Comparison | `>1000` |
| `a*`, `a?c` | Wildcard | `SO-10*` |
| `=a` | Exact value | `=Joe Block` |
| `""` or `!""` | Empty or not empty | |
| `t`, `t-7`, `t+1` | Today, 7 days ago, tomorrow | `t-30..t` |
| Period keywords | Whole periods | `thismonth`, `lastmonth..thismonth` |

Period keywords: `yesterday`, `tomorrow`, `thisweek`, `lastweek`, `nextweek`, `thismonth`, `lastmonth`, `nextmonth`, `thisquarter`, `lastquarter`, `thisyear`, `lastyear`, `nextyear`. Weeks start on Monday.

Dates use `DD/MM/YYYY`, `DD/MM/YY` or `YYYY-MM-DD`. A date range includes the whole last day. Type numbers without thousand separators, because the comma separates list items.

### Find from the toolbar

![Quick Find dialog with a description of each field and button](https://raw.githubusercontent.com/rusliraffasya/QuickSift-iDempiere/main/quicksift-quick-find.png)

1. Click the **Quick Find** button at the end of the window toolbar, or press Ctrl+Shift+F.
2. In **Search in**, choose **All columns** or one column.
3. Type a value and press Enter.

The button shows the number of active filters. To save the active filters, type a name in **Save as** and click **Save**. Pick a saved filter under **Favorites** and click **Apply** to use it again. Favorites are stored per user and per tab. Ctrl+Shift+X clears all filters of the active tab.

### Right-click menu

![Right-click menu on a grid cell with a description of each item](https://raw.githubusercontent.com/rusliraffasya/QuickSift-iDempiere/main/quicksift-context-menu.png)

Right-click a data cell in the grid view:

| Menu item | What it does |
| --- | --- |
| Filter by selection | Shows only records with the same value. |
| Exclude selection | Hides records with the same value. |
| Filter this column... | Opens Quick Find with this column already chosen. |
| View detail | Opens the referenced record of an `_ID` column in its own window. |
| Copy value | Copies the cell value. |
| Copy row | Copies the row with a header line, ready to paste into a spreadsheet. |
| Clear all filters | Removes all filters of the tab. |

**View detail** checks the role first. When the role cannot see the record or has no access to its window, the item shows "View detail (no access)" and is disabled.

## Limitations

- Tested on iDempiere 11 only.
- Filters are added on top of the window query: the tab where clause, the Find or zoom query and the "only current rows" mode stay active. Clearing the filters returns to that state.
- The right-click menu does not open on an input field that is being edited. That field keeps the browser menu for copy and paste.
- Totals are not calculated above 20,000 rows.
- Favorites are stored as files under `$IDEMPIERE_HOME/quicksift/favorites/`. In a cluster, every node needs the same folder.
- The clipboard can be blocked on plain `http`. QuickSift then shows a box with the text selected, so the user can press Ctrl+C.

## Related pages

- [System Configurator](/docs/basic-development/system-configurator)
