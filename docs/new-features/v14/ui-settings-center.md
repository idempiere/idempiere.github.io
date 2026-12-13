---
sidebar_label: UI Settings Center
sidebar_position: 9
description: Introduces a unified, searchable, role-aware UI Settings tab in the ZK Web UI for personal preferences, dashboard gadgets, personal customizations, curated UI SysConfig keys, and an admin customization hub.
tags:
  - functional
  - technical
  - ui
applies_to: ">=14"
last_reviewed: 2026-12-12
---

# UI settings center

**Goal:** Functional & Technical  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7257](https://idempiere.atlassian.net/browse/IDEMPIERE-7257)  
**Version:** iDempiere 14

## The problem

UI customization options in iDempiere's ZK Web UI are spread across many separate windows and tables:

- Personal behavior toggles live in the compact **Preference** popup (`AD_UserPreference`).
- Dashboard gadget visibility and layout are configured separately in the Dashboard Gadgets dialog (`PA_DashboardPreference`).
- Personal grid, listbox, and field default customizations (`AD_Tab_Customization`, `AD_Wlistbox_Customization`, `AD_Preference`) have no single screen where a user can review or reset them.
- Dozens of UI-related `AD_SysConfig` keys (theme, desktop layout, paging, grid behavior, browser and mobile options) must be looked up by exact key name in **System Configurator**, without grouping, typed input controls, or guidance on whether a reload is needed.
- Administrative UI customization windows (`AD_UserDef_Win`, `AD_UserDef_Info`, `AD_UserDef_Proc`, `AD_UserDef_Form`, `AD_UserDef_Theme`, `AD_ToolBarButtonRestrict`, `AD_Style`, `AD_StatusLine`, `AD_CtxHelp`) are scattered across different menu folders.

Because of this fragmentation, both end users and administrators struggle to discover and manage UI customizations.

## What changed

A new unified, role-aware, searchable **UI Settings** embedded desktop tab (`WUISettingsWindow`) brings personal preferences, dashboard gadgets, personal customizations, curated UI `AD_SysConfig` settings, and administrative customization tools together in one place.

### Opening UI Settings

1. Click the user badge in the top-right header (`UserPanel`).
2. Click **UI Settings** (located directly below the existing **Preference** button).

The existing **Preference** popup (`WPreference`) remains unchanged, including developer-only options such as **Dictionary Maintenance**, **Log Migration Scripts**, and **Migration Script Comment**.

If **UI Settings** is already open, clicking it again focuses the existing tab rather than opening a duplicate. When opened while a Window (`ADWindow`), Info Window (`InfoPanel`), Process/Report dialog (`ProcessDialog`), or Form (`ADForm`) is active, **UI Settings** captures that active context to offer contextual quick-customize shortcuts in the **Admin Customizations** hub.

### Navigation and live search

- **Category sidebar:** Settings are organized into 7 built-in categories split into personal and administrative sections. On narrow/mobile viewports, the sidebar collapses into a category dropdown selector.
- **Role-aware visibility:** Administrative categories are shown only when the logged-in role has read/write access to `AD_SysConfig` or access to the corresponding customization windows.
- **Cross-category search:** Typing in the search box filters settings across all visible categories by label, description, group name, and raw `AD_SysConfig` key name.

### Built-in categories

| Category | Audience | What it manages |
| --- | --- | --- |
| **Personal** (`personal`) | All users | Auto-saving controls for personal `AD_UserPreference` options (such as auto-commit, auto-new, decimal point, page size, grid/form view defaults). Excludes developer-only migration script switches. |
| **Dashboard** (`dashboard`) | All users | Inline visibility toggles for accessible Dashboard Gadgets (`PA_DashboardContent` / `PA_DashboardPreference`), plus a launcher for the **Dashboard Gadgets** (`WGadgets`) layout dialog. |
| **My Customizations** (`my-customizations`) | All users | Lists the current user's personal `AD_Tab_Customization`, `AD_Wlistbox_Customization`, and `AD_Preference` records (excluding internal `RecentMenuItems`) with one-click reset/delete. |
| **Appearance** (`appearance`) | Administrators | Curated `AD_SysConfig` keys for theme, branding, logos, and colors. |
| **Desktop** (`desktop`) | Administrators | Curated `AD_SysConfig` keys for desktop header, tabs, menu, and navigation behavior. |
| **Windows & Grids** (`windows-grids`) | Administrators | Curated `AD_SysConfig` keys for windows, forms, grids, info windows, mobile, and reports. |
| **Admin Customizations** (`admin-customizations`) | Administrators | Role-filtered hub cards with live active record counts and zoom links (`AEnv.zoom()`) for `AD_UserDef_Win`, `AD_UserDef_Info`, `AD_UserDef_Proc`, `AD_UserDef_Form`, `AD_UserDef_Theme`, `AD_ToolBarButtonRestrict`, `AD_Style`, `AD_StatusLine`, and `AD_CtxHelp`, plus a contextual quick-customize card for the active Window, Info Window, Process/Report dialog, or Form. |

### Scoped `AD_SysConfig` editing for administrators

For the 48 curated UI `AD_SysConfig` settings in **Appearance**, **Desktop**, and **Windows & Grids**:

- **Typed controls:** Settings render according to their declared `ValueType` (`BOOLEAN`, `INTEGER` with min/max bounds, `STRING`, `CHOICE`, `EDITABLE_CHOICE`, and `COLOR` with a live color swatch preview).
- **Effective value and source badge:** Each row shows the effective value and its inheritance source (`ORG`, `TENANT`, `SYSTEM`, or `DEFAULT`).
- **Scope switcher and `ConfigurationLevel` enforcement:** Tenant administrators can switch between Tenant scope (`AD_Org_ID = 0`) and accessible Organization scopes. Each key respects its `AD_SysConfig.ConfigurationLevel` (`S` System, `C` Client/Tenant, `O` Organization); System-only (`S`) keys are read-only for Tenant administrators and editable by System administrators.
- **Auto-save and Reset to Inherited:** Changes save automatically on toggle/selection or blur/Enter with an inline saved indicator, immediately invalidating the `MSysConfig` cache (`CacheMgt.get().reset(MSysConfig.Table_Name)`). Scoped overrides can be cleared back to their inherited value with **Reset to Inherited**.
- **Reload banner:** Changing a setting whose `ReloadBehavior` is `REOPEN_WINDOW` or `RELOAD_PAGE` displays a non-intrusive top banner explaining whether to reopen affected windows or reload the browser page (with a **Reload Page** button).

## Extending UI Settings from a plugin

Plugins can register their own categories and curated `AD_SysConfig` UI settings by implementing the OSGi service interface `org.adempiere.webui.settings.IUISettingProvider` (exported from `org.adempiere.ui.zk`).

`UISettingRegistry` discovers all registered `IUISettingProvider` services via `Service.locator()`, merges and sorts their categories and descriptors, and makes them automatically searchable in **UI Settings**.

### Example provider

```java
package com.example.myplugin.settings;

import java.util.List;

import org.adempiere.webui.settings.IUISettingProvider;
import org.adempiere.webui.settings.UISettingCategory;
import org.adempiere.webui.settings.UISettingDescriptor;
import org.adempiere.webui.settings.UISettingDescriptor.ReloadBehavior;
import org.adempiere.webui.settings.UISettingDescriptor.ValueType;
import org.osgi.service.component.annotations.Component;

@Component(service = IUISettingProvider.class)
public class MyPluginUISettingProvider implements IUISettingProvider {

	private static final String CAT_MY_PLUGIN = "my-plugin-ui";

	@Override
	public List<UISettingCategory> getCategories() {
		return List.of(
			new UISettingCategory(
				CAT_MY_PLUGIN,
				"MyPlugin_UISettings",
				"My Plugin UI",
				"z-icon-puzzle-piece",
				70,
				true)
		);
	}

	@Override
	public List<UISettingDescriptor> getSysConfigSettings() {
		return List.of(
			UISettingDescriptor.builder("MY_PLUGIN_ENABLE_BANNER", CAT_MY_PLUGIN, ValueType.BOOLEAN)
				.group("Banner")
				.label("Enable Custom Banner")
				.description("Display the custom plugin notification banner in the desktop header.")
				.defaultValue("N")
				.reload(ReloadBehavior.RELOAD_PAGE)
				.sequence(10)
				.build(),
			UISettingDescriptor.builder("MY_PLUGIN_PAGE_SIZE", CAT_MY_PLUGIN, ValueType.INTEGER)
				.group("Grid")
				.label("Default Page Size")
				.description("Maximum rows loaded per page in custom plugin grids.")
				.defaultValue("50")
				.range(10, 500)
				.reload(ReloadBehavior.REOPEN_WINDOW)
				.sequence(20)
				.build()
		);
	}
}
```

## Technical notes

- **Exported package:** `org.adempiere.webui.settings` in `org.adempiere.ui.zk` (`IUISettingProvider`, `UISettingCategory`, `UISettingDescriptor`, `UISettingRegistry`, `CoreUISettingProvider`, `SysConfigSettingService`, `UserCustomizationService`, `WUISettingsWindow`).
- **OSGi service:** `CoreUISettingProvider` is registered via `OSGI-INF/org.adempiere.webui.settings.CoreUISettingProvider.xml`.
- **Theme support:** Dedicated `ui-settings.css.dsp` fragments are included in both `org.idempiere.zk.iceblue_c.theme` (`iceblue_c`) and `org.idempiere.zk.breeze.theme` (`default`).
- **Automated tests:** `org.idempiere.test.ui.UISettingsServiceTest` covers registry loading and search, scoped `AD_SysConfig` resolution/save/reset and `ConfigurationLevel` enforcement, personal preference and customization management, and Admin Hub target resolution.

## Migration impact

None. Existing `AD_UserPreference`, `PA_DashboardPreference`, `AD_Tab_Customization`, `AD_Wlistbox_Customization`, `AD_Preference`, and `AD_SysConfig` records are used directly, and existing screens (`WPreference`, `WGadgets`, **System Configurator**, and `AD_UserDef_*` windows) continue to work unchanged.

## Related tickets

- [IDEMPIERE-7257](https://idempiere.atlassian.net/browse/IDEMPIERE-7257)
