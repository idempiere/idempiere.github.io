---
sidebar_label: Customizable Keyboard Shortcuts
sidebar_position: 11
description: Customize iDempiere web client keyboard shortcuts per user, Tenant, or System with presets, conflict checks, and scoped dispatching.
tags:
  - user-experience
  - technical
applies_to: ">=14"
last_reviewed: 2026-12-29
---

# Customizable keyboard shortcuts

**Goal:** User Experience  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7279](https://idempiere.atlassian.net/browse/IDEMPIERE-7279)  
**Version:** iDempiere 14

## The problem

Previously, keyboard shortcuts in the ZK web client were hardcoded across individual UI classes (`ADWindowToolbar`, `BreadCrumb`, `DetailPane`, `QuickGridView`, `HeaderPanel`, `InfoPanel`, `UserPanel`, and `WindowContainer`) using a single global `Keylistener` `ctrlKeys` string. Users could not view all available shortcuts in one place, change conflicting bindings, or unbind shortcuts they did not want.

On macOS, plain `Alt` (`Option`) combinations conflicted with dead-key and special-character input. On Windows and Linux, users who preferred familiar `Ctrl` combinations (such as `Ctrl+S` to save or `Ctrl+F` to find) had no way to rebind actions. In addition, the legacy `Keylistener` did not support arbitrary multi-modifier or `Meta`/`Cmd` combinations, and tooltips displayed hardcoded key labels that could not adapt to user preferences or OS conventions.

## What changed

iDempiere 14 introduces a semantic keyboard shortcut manager (`ShortcutManager`), an upgraded `Keylistener` component, a unified **Keyboard Shortcuts** dialog (`WKeyboardShortcuts`), and dictionary support for custom toolbar button shortcuts.

### Keyboard shortcuts dialog

Users can open the **Keyboard Shortcuts** modal from three places:

- Press `Alt+/` (or the configured shortcut for **Show Keyboard Shortcuts**).
- Click the user menu in the top bar and select **Keyboard Shortcuts**.
- Open **Preference** and click **Keyboard Shortcuts**.

Inside the dialog:

- **Search and category filter:** Filter actions by name, category, action ID, or key combination, or narrow the list to one category (Desktop, Window Toolbar, Navigation, Detail Pane, Quick Form, or Info Panel).
- **Interactive key capture:** Click any shortcut keycap badge to record a new key combination. Press `Esc` to cancel recording.
- **Clear and reset per action:** Use the row eraser icon to unbind an action, or the reset icon to restore that action to its inherited default.
- **Live validation:**
  - Same-scope conflicts (including conflicts with fixed structural keys such as `Enter` in a window or arrow keys in Quick Form) are highlighted in red and block saving until resolved.
  - Shortcuts in a narrower scope that shadow a `GLOBAL` shortcut display a warning.
  - Combinations commonly reserved by browsers (for example `Ctrl+W`/`Ctrl+T` on Windows/Linux or `Cmd+W`/`Cmd+Q` on macOS) display a warning.
- **Live tooltip updates:** Saving changes immediately updates client bindings, toolbar button tooltips, and the Global Search placeholder without reloading the browser.

![Customizable keyboard shortcuts](/img/docs/new-features/v14/customizable-keyboard-shortcuts.png)

### Built-in presets

The dialog provides three one-click presets plus **Reset All**:

- **Classic (Alt):** Applies iDempiere's traditional `Alt+*` and `Alt+Shift+*` bindings across all scopes.
- **Modern (Ctrl):** Uses familiar non-reserved `Ctrl+*` bindings for Windows and Linux (`Ctrl+S` Save, `Ctrl+Shift+S` Save and Create / Quick Form Save and Close, `Ctrl+F` Find, `Ctrl+P` Print, `Ctrl+K` Global Search, `Ctrl+/` Show Keyboard Shortcuts) and `Ctrl+Alt+*` or `Alt+*` for keys reserved by browsers or text editing (`C`, `V`, `X`, `A`, `Z`, `W`, `T`, `N`, `R`, `L`, `Q`).
- **macOS Preset:** Uses `Ctrl+Alt+*` and `Ctrl+Shift+*` combinations to avoid macOS `Option` special characters and `Cmd` browser tab shortcuts. On macOS browsers, shortcuts are formatted with macOS symbols (`⌃`, `⌥`, `⇧`, `⌘`).
- **Reset All:** Clears all overrides at the currently selected edit level so bindings inherit from the layer below.

### Override hierarchy and admin scopes

Shortcut bindings resolve in the following precedence order (highest priority last):

1. Built-in core defaults (and plug-in `IShortcutProvider` defaults).
2. `AD_ToolBarButton.ShortcutKey` defaults for Window and Detail toolbar buttons.
3. System-level `AD_SysConfig` key `ZK_SHORTCUT_KEYS` (`AD_Client_ID = 0`).
4. Tenant-level `AD_SysConfig` key `ZK_SHORTCUT_KEYS` (current Tenant).
5. User-level `AD_UserPreference.ShortcutKeys`.

Authorized administrators see a scope selector in the **Keyboard Shortcuts** dialog to edit:

- **My Preferences** (`USER`) for every user.
- **Tenant Default** (`TENANT`) when the role has read-write access to the System Configurator window, update permission on `AD_SysConfig` for Organization `*`, and the System `ZK_SHORTCUT_KEYS` record is not locked to System level (`ConfigurationLevel = S`).
- **System Default** (`SYSTEM`) when logged into the "System" Tenant with read-write access to System Configurator and update permission on `AD_SysConfig`.

### Scoped dispatching and upgraded Keylistener

Shortcuts are dispatched by semantic action ID (`onShortcut`) through prioritized scopes:

1. `MODAL` (topmost open modal dialog, such as **Keyboard Shortcuts** or a lookup `InfoPanel`). While a modal scope is active, underlying `QUICKGRID`, `WINDOW`, and `INFO` bindings are suppressed on the client.
2. `QUICKGRID` (active Quick Form grid; shadows `WINDOW` shortcuts and supports nested Quick Forms).
3. `INFO` (active Info Panel tab) or `WINDOW` (active AD Window, Form, Process, Workflow, or Report tab).
4. `GLOBAL` (desktop-wide shortcuts such as Menu, Global Search, Window List, Next/Previous Tab, Email Support, Create Request, and Keyboard Shortcuts Help).

The client-side `KeyListener.js` runs in the bubbling phase so ZK widgets (`Combobox`, `GlobalSearch`, `RecordSwitcherPopup`, multiline text fields, and modal `onOk`/`onCancel` handlers) keep normal keyboard behavior. It ignores IME composition events and `AltGraph` typing inside text inputs, and falls back to physical `evt.code` for dead keys and non-Latin keyboard layouts.

## How to use it

### Customize your own shortcuts

1. Open the **Keyboard Shortcuts** dialog from the user menu, from **Preference**, or by pressing `Alt+/`.
2. Optional: select a preset (**Classic (Alt)**, **Modern (Ctrl)**, or **macOS Preset**) as a starting point.
3. Click the keycap badge for any action and press the new key combination (or press `Esc` to cancel).
4. Use the row eraser icon to unbind an action or the reset icon to revert it to its inherited default.
5. Resolve any red same-scope conflict messages, then click **OK** to save.

### Configure tenant or System defaults

1. Log in with an administrator role that has read-write access to the **System Configurator** window.
2. Open the **Keyboard Shortcuts** dialog and choose **Tenant Default** or **System Default** in the scope selector.
3. Apply a preset or customize individual actions, then click **OK** to save.

### Set a default shortcut for a toolbar button

1. Log in as System Administrator and open the **Toolbar Button** window.
2. Select a Window toolbar button or a Detail toolbar button record.
3. Enter a canonical key combination in the **Shortcut Key** (`ShortcutKey`) field, for example `alt+shift+k` or `ctrl+alt+b`.
4. Save the record. New sessions pick up the shortcut as the built-in default for that button, and users can further override it in **Keyboard Shortcuts**.

## Configuration

| System Configurator key | Default | Level | What it does |
| --- | --- | --- | --- |
| `ZK_SHORTCUT_KEYS` | `{}` | Tenant | JSON object mapping shortcut action IDs to canonical key combinations (for example `{"window.toolbar.save":"ctrl+s"}`). An empty string value unbinds an action. Values are stored in `AD_SysConfig.Value` (up to 4000 characters). |

New Application Dictionary columns:

- `AD_UserPreference.ShortcutKeys` (`TEXT` / `CLOB`): Stores the user's personal JSON shortcut overrides. Excluded from session context (`Env.setContext`) and hidden as read-only in the User Preference window because it is managed through the **Keyboard Shortcuts** dialog.
- `AD_ToolBarButton.ShortcutKey` (`VARCHAR(60)` / `VARCHAR2(60 CHAR)`): Optional default key combination for Window (`Action = W`) and Detail (`Action = D`) toolbar buttons, displayed on both the Window and Detail toolbar button tabs.

## Technical notes

The shortcut framework lives in the exported package `org.adempiere.webui.shortcut` in `org.adempiere.ui.zk`:

- `ShortcutManager`: Per-desktop manager retrieved via `ShortcutManager.getCurrent()` or `IWebClient.getShortcutManager()`. Manages effective bindings, scope stacks (`pushModalScope`, `activateQuickGridScope`, `setActiveTabScope`), handler registration (`registerHandler` with automatic detach cleanup), dynamic tooltips (`bindTooltip`, `bindPlaceholder`), and persistence (`saveOverrides`).
- `ShortcutRegistry`: Holds all core action ID constants and merges core actions, `AD_ToolBarButton` entries (`window.toolbar.custom.*` and `window.detail.custom.*`), and OSGi `IShortcutProvider` services.
- `ShortcutAction`, `ShortcutScope`, `ShortcutEvent`, `IShortcutHandler`, `ShortcutKeyUtil`: Immutable action definitions, scope priorities, event payload, handler functional interface, and key normalization/conflict helpers.
- `IShortcutProvider`: OSGi service interface that plug-ins can register to declare custom shortcut actions shown in **Keyboard Shortcuts**.

The following example registers a custom shortcut action from an OSGi plug-in (tested on iDempiere 14):

```java title="src/com/example/shortcut/MyShortcutProvider.java"
package com.example.shortcut;

import java.util.List;

import org.adempiere.webui.shortcut.IShortcutProvider;
import org.adempiere.webui.shortcut.ShortcutAction;
import org.adempiere.webui.shortcut.ShortcutRegistry;
import org.adempiere.webui.shortcut.ShortcutScope;
import org.osgi.service.component.annotations.Component;

@Component(service = IShortcutProvider.class, immediate = true)
public class MyShortcutProvider implements IShortcutProvider {

	public static final String ACTION_MY_TOOL = "plugin.example.myTool";

	@Override
	public List<ShortcutAction> getShortcuts() {
		return List.of(
			ShortcutAction.builder(ACTION_MY_TOOL, ShortcutScope.WINDOW)
				.category(ShortcutRegistry.CAT_WINDOW_TOOLBAR)
				.label("MyPluginTool")
				.labelFallback("Run My Tool")
				.defaultBinding("ctrl+alt+k")
				.commitFocus(true)
				.build()
		);
	}
}
```

To handle the action inside a UI component, register a scoped handler with `ShortcutManager.getCurrent().registerHandler(ShortcutScope.WINDOW, component, MyShortcutProvider.ACTION_MY_TOOL, event -> { ... return true; })`.

`org.zkforge.keylistener.Keylistener` also adds multi-modifier and `Meta`/`Cmd` (`!`) parsing in `setCtrlKeys(...)` (for example `^$a`, `!k`) alongside the new `setShortcutConfig(String)` and `setCaptureMode(boolean)` properties.

## Migration impact

- **Database:** Apply the `IDEMPIERE-7279` migration scripts to add `AD_UserPreference.ShortcutKeys`, `AD_ToolBarButton.ShortcutKey`, the `ZK_SHORTCUT_KEYS` System Configurator entry, and the new `AD_Message` records.
- **Default behavior:** Existing Classic (`Alt`) shortcuts remain the default, so users see no unexpected key changes after upgrading.
- **Plug-in API:** `IWebClient.getKeylistener()` and `AdempiereWebUI.getKeylistener()` are marked `@Deprecated(since = "14", forRemoval = false)` in favor of `getShortcutManager()`. `QuickGridView.CNTRL_KEYS` and `QuickGridView.keyListener` are also deprecated. Existing plug-ins that attach `Events.ON_CTRL_KEY` listeners to `Keylistener` continue to work because `AdempiereWebUI` keeps `ctrlKeys` initialized and `Keylistener` enables legacy `onCtrlKey` forwarding automatically whenever an `ON_CTRL_KEY` listener is registered.

## Related tickets

- [IDEMPIERE-7279](https://idempiere.atlassian.net/browse/IDEMPIERE-7279)
