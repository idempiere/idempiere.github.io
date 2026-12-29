---
sidebar_label: Runtime Blacklist Management
sidebar_position: 11
description: Manage OSGi component and event handler blacklists at runtime with live reload, diagnostics, console commands, and monitor and Plugin Manager UIs.
tags:
  - development
  - technical
applies_to: ">=14"
last_reviewed: 2026-12-29
---

# Runtime component and event handler blacklist management

**Goal:** Technical  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-7278](https://idempiere.atlassian.net/browse/IDEMPIERE-7278)  
**Version:** iDempiere 14

## The problem

Previously, disabling OSGi Declarative Services (DS) components (`{IDEMPIERE_HOME}/components.blacklist`) or OSGi event handlers (`{IDEMPIERE_HOME}/event.handlers.blacklist`) had several limitations for developers and administrators:

- Every change required editing a file on the server filesystem and restarting iDempiere.
- There was no way to inspect, toggle, or reload blacklists from the OSGi console, `idempiereMonitor`, or the Plugin Manager form.
- Misspelled component names, handler classes, event topics, or malformed lines failed silently with no warning or suggestion.
- `ComponentBlackListService` acquired `ServiceComponentRuntime` once during activation, only listened to `ServiceEvent.REGISTERED` (missing non-service immediate DS components and hot-reloaded bundles), could record duplicate entries in `disableQueue`, and logged through `System.out` and `System.err` instead of `CLogger`.
- `EventManager` discarded registration metadata for blacklisted event handlers, so handlers could not be re-enabled at runtime without a restart.

## What changed

Both `components.blacklist` and `event.handlers.blacklist` now support node-local runtime management, live reload, diagnostics, and safer lifecycle handling, with no database or Application Dictionary changes required.

### Reliability and diagnostics

- **SCR and bundle lifecycle tracking:** `ComponentBlackListService` tracks `ServiceComponentRuntime` with a `ServiceTracker`, listens to `BundleEvent.STARTED` to disable non-service immediate DS components and keep components disabled after bundle hot reloads, and stores state in synchronized deduplicated collections keyed by bundle ID and component name. All logging uses `CLogger`.
- **Retained event handler registrations:** `EventManager` retains each registered `EventHandler` along with its resolved handler or delegate class name, original topics, and LDAP filter even when initially blacklisted. Toggling or reloading reconciles active OSGi `EventHandler` service registrations immediately without touching unaffected handlers.
- **Unmatched entry detection:** After framework startup (`FrameworkEvent.STARTED`) and after every reload, both services log `WARNING` messages for unmatched component names, unmatched handler classes or topics, and malformed lines. Suggestions include closest matches using case-insensitive exact, simple-name, substring, and edit-distance matching.
- **Self-protection guardrail:** `org.adempiere.base.event.EventManager`, `org.adempiere.base.ds.DynamicServiceLocator`, `org.compiere.db.DB_PostgreSQL`, `org.compiere.db.DB_Oracle`, `org.idempiere.felix.webconsole.security.provider`, and `org.idempiere.model.RequiredPluginValidator` are protected from runtime disabling. File entries referencing them are ignored with a warning.
- **Loaded-target validation:** Runtime APIs, the console command, `idempiereMonitor`, and Plugin Manager only allow disabling currently loaded components or registered event handlers and report closest-match hints for unknown names. Manual edits to the blacklist files still work for pre-blocking plugins that are not loaded yet. Those entries appear as unmatched until the bundle starts.

### Persistence, temporary mode, and reload

- **Persist by default:** Disabling or enabling a component or event handler updates `{IDEMPIERE_HOME}/components.blacklist` or `{IDEMPIERE_HOME}/event.handlers.blacklist` using atomic file replacement while preserving existing `#` comments, blank lines, and unrelated entries.
- **Temporary overrides:** Passing `persist = false` in the Java API, `--temp` in the OSGi console, clicking the `(Temp)` buttons in `idempiereMonitor`, or clearing **Persist to file** in Plugin Manager applies the change in memory only for quick testing.
- **Explicit reload:** Reloading from disk clears all temporary overrides, re-reads the blacklist file, reconciles active component and event handler states, and reports newly disabled, newly enabled, and unmatched entries. There is no background file watcher.
- **Wildcard topic expansion:** When an event handler is blacklisted with `[*]` and you enable a single topic, the rule expands to the handler's remaining registered topics minus the re-enabled topic. Enabling `*` removes the wildcard entry.

:::note

All runtime blacklist operations are node-local and operate on the current JVM and its local `{IDEMPIERE_HOME}` files. This matches the existing bundle Start and Stop behavior in the Plugin Manager form.

:::

## OSGi console command

`BaseActivator` registers an Equinox `CommandProvider` exposing the unified `blacklist` command:

```text
blacklist status|list
blacklist components [filter]
blacklist handlers [filter]
blacklist disable <componentName> [--temp]
blacklist enable <componentName> [--temp]
blacklist disable-handler <className[topic1,topic2|*]> [--temp]
blacklist enable-handler <className[topic1,topic2|*]> [--temp]
blacklist reload [components|handlers]
blacklist check
```

Example session in the OSGi console:

```text
osgi> blacklist components CommandProvider
osgi> blacklist disable org.idempiere.ui.zk.command.DocumentCommandProvider --temp
Disabled component: org.idempiere.ui.zk.command.DocumentCommandProvider [temp]
osgi> blacklist status
osgi> blacklist check
osgi> blacklist reload components
```

For `disable-handler` and `enable-handler`, you can also pass the class name and topics as two separate arguments. Use `blacklist enable-handler <rawEntry>` to remove a malformed line from `event.handlers.blacklist`.

## iDempiere monitor

On `/idempiereMonitor`, the **Disabled Components** and **Disabled Event Handlers** summary rows now display red unmatched-entry counts when stale or malformed entries exist, along with links to two management pages:

- **Manage Components** (`idempiereMonitor?ComponentBlacklist=Yes`): Filter by text or status (`All`, `Enabled`, `Blacklisted`, `Unmatched`), view bundle, service interfaces, SCR state, and blacklist status, disable or enable (persisted or temporary), remove unmatched entries, and run **Reload from File**.
- **Manage Event Handlers** (`idempiereMonitor?EventHandlerBlacklist=Yes`): Filter by text or status (`All`, `Active`, `Blacklisted`, `Unmatched`), view handler class, event topic, LDAP filter, and blacklist status, disable or enable a single topic or `*` (persisted or temporary), remove unmatched or malformed entries, and run **Reload from File**.

![iDempiere monitor components](/img/docs/new-features/v14/server-monitor-components.png)

![iDempiere monitor event handlers](/img/docs/new-features/v14/server-monitor-event-handlers.png)

All state-changing actions on both pages require HTTP `POST` with a per-session CSRF token, and rendered values are HTML-escaped.

## Plugin manager form

The System Administrator **Plugin Manager** form (`WPluginManager`, see [Manage Plugins on WebUI](/docs/new-features/v6.2/manage-plugins-on-webui)) now uses a three-tab layout:

1. **Plugins:** Existing OSGi bundle list with Start and Stop actions.
2. **Components:** Search box, status filter (`All`, `Enabled`, `Blacklisted`, `Unmatched`), **Persist to file** checkbox (checked by default), **Refresh**, **Reload from File**, unmatched-entry warning banner, and **Disable** and **Enable** buttons (**Enable** changes to **Remove** when an unmatched entry is selected). Protected components cannot be disabled.
3. **Event Handlers:** Search box, status filter (`All`, `Active`, `Blacklisted`, `Unmatched`), **Persist to file** checkbox (checked by default), **Refresh**, **Reload from File**, unmatched-entry warning banner, and **Disable Topic**, **Disable All (*)**, **Enable Topic** (**Remove** for unmatched entries), and **Enable All (*)** buttons.

![Plugin manager form components](/img/docs/new-features/v14/plugin-manager-components.png)

![Plugin manager form event handlers](/img/docs/new-features/v14/plugin-manager-event-handlers.png)


Disabling a component or event handler prompts for confirmation before applying the change. The new tabs reuse existing `AD_Message` keys with English fallbacks, so no dictionary migration script is required.

## Technical notes

Existing methods (`ComponentBlackListService.getBlackListComponentNames()` and `IEventManager.getDisabledEventHandlers()`) keep their signatures and behavior. New public APIs are additive and backward-compatible.

### Shared diagnostic record

- `org.adempiere.base.UnmatchedBlackListEntry(String entry, String reason, List<String> suggestions)`

### Component blacklist API (`org.adempiere.base.ComponentBlackListService`)

- Records: `ComponentInfo`, `ReloadResult`
- Constant: `BLACKLIST_FILE_NAME` (`"components.blacklist"`)
- Static methods:
  - `getBlackListFile()`
  - `isProtectedComponent(String componentName)`
  - `getConfiguredBlackListNames()`
  - `getComponents()` and `getComponents(String filter)`
  - `getUnmatchedEntries()`
  - `disableComponent(String componentName, boolean persist)`
  - `enableComponent(String componentName, boolean persist)`
  - `removeBlackListEntry(String componentName, boolean persist)`
  - `reload()`

### Event handler blacklist API (`org.adempiere.base.event`)

- Records: `EventHandlerInfo`, `EventHandlerReloadResult`
- Constant on `EventManager`: `BLACKLIST_FILE_NAME` (`"event.handlers.blacklist"`)
- Static method on `EventManager`: `getBlackListFile()`
- New `default` methods on `IEventManager` (implemented by `EventManager`):
  - `getRegisteredEventHandlers()`
  - `getUnmatchedBlackListEntries()`
  - `disableEventHandler(String className, String topicOrWildcard, boolean persist)`
  - `enableEventHandler(String className, String topicOrWildcard, boolean persist)`
  - `removeEventHandlerBlackListEntry(String entry, boolean persist)`
  - `reloadEventHandlerBlackList()`

### File templates

`components.blacklist.template` and `event.handlers.blacklist.template` now document that edits apply on startup or after live reload via the OSGi console (`blacklist reload`), `idempiereMonitor`, or the Plugin Manager form.

### Related documentation

- [Disable OSGi Event Handler](/docs/new-features/v11/disable-osgi-event-handler)
- [Manage Plugins on WebUI](/docs/new-features/v6.2/manage-plugins-on-webui)

## Migration impact

None. Existing `components.blacklist` and `event.handlers.blacklist` file formats and public method signatures remain unchanged, and no database migration scripts are required.

## Related tickets

- [IDEMPIERE-7278](https://idempiere.atlassian.net/browse/IDEMPIERE-7278)
