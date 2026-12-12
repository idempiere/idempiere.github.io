---
description: "Soropeza Theme gives iDempiere 13 a modern look: any accent color, dark mode, a branded login and dashboard gadgets, set from one form."
tags: [user-experience, functional]
applies_to: "13"
last_reviewed: "2026-12-08"
sidebar_position: 3
---

# Soropeza Theme

- **Maintainer:** Sergio Oropeza
- **Status:** Stable
- **License:** GPL-2.0-or-later
- **Sources:** [GitHub](https://github.com/sergioropeza/com.soropeza.theme)

Soropeza Theme gives iDempiere 13 a modern look: one accent color, an optional dark mode, a split-screen login with your brand and three dashboard gadgets. Everything is set from a single form, with no CSS or SQL.

It does not replace the default theme. The plugin is a fragment of `org.adempiere.ui.zk` that layers on top of `iceblue_c`, so fixes to the core theme keep arriving. Removing the bundle brings back the standard look.

![Dashboard](/img/available-plugins/soropeza-theme/dashboard-light.jpg)

## Features

- Any accent color, with the hover, selection and focus shades derived from it and a WCAG contrast check. Eight ready-made sample styles.
- Dark mode for everyone, a role, a user or an organization, through Theme Customization.
- Two buttons next to the user name let each user switch between light, dark and automatic, and between normal and compact density.
- Data windows designed for labels above the fields (`ZK_FIELD_LABEL_ABOVE_INPUT`), with collapsible field groups as cards and a configurable label size.
- Optional split-screen login with a brand panel: color, logo and translatable texts.
- Dashboard gadgets Indicators, Pending documents and Performance, tested on a database with millions of documents.
- The **Theme Configuration** form gathers every option on one screen and stores it in the standard places (System Configurator, Message, Theme Customization, Dashboard Content).

![Split-screen login](/img/available-plugins/soropeza-theme/login.jpg)

![Dark mode](/img/available-plugins/soropeza-theme/dashboard-dark.jpg)

## Versions

Download the jar and the 2Pack from [GitHub Releases](https://github.com/sergioropeza/com.soropeza.theme/releases).

| iDempiere | Java | Plugin version | Bundle version |
|---|---|---|---|
| 13 (ZK 10.3) | 17 | 1.0.0 | 13.0.0 |

It needs the default theme: System Configurator key `ZK_THEME` = `iceblue_c`.

## Installation

1. Download `com.soropeza.theme_13.0.0.<qualifier>.jar` and `2Pack_1.0.0.zip`.
2. Copy the jar to the `plugins/` folder of the server (or install it from the Felix web console at `https://<server>/osgi/system/console/bundles`) and **restart** the server. Fragments attach to their host only at startup.
3. Log in as System and import `2Pack_1.0.0.zip` from the **Pack In** window. It creates the `SOP` entity type, the Theme Configuration form, its menu entry and the login texts.
4. Reload the browser clearing the cache (Ctrl+Shift+R).

## Configuration

Open **Application Dictionary → Theme Configuration**. Nothing changes until you press Save.

![Theme Configuration](/img/available-plugins/soropeza-theme/config-styles.jpg)

| Tab | Options | Level |
|---|---|---|
| Appearance | Sample styles, accent color and label size | System |
| Appearance | Labels above the fields | Tenant |
| Dark mode | Who gets dark mode: everyone, a role or a user, and the organization | Tenant |
| Login | Split-screen login, left panel, color and logo, with a preview | System |
| Login texts | The 11 texts of the login panel in every system language, and which ones are hidden | System |
| Dashboard | The three gadgets of the plugin | Tenant |

System settings are read-only from other tenants. To give tenant roles access to the form, run **Role Access Update**.

![Data window with labels above the fields](/img/available-plugins/soropeza-theme/window.jpg)

The [technical guide](https://github.com/sergioropeza/com.soropeza.theme/blob/main/docs/TECHNICAL.md) explains where each option is stored, how to set it by hand and which indexes help the gadgets on large databases.

:::note

Importing the 2Pack again puts the login panel color and the login texts back to their defaults. Set them again from the form afterwards.

:::

## Uninstall

Before removing the bundle, turn off what points to files of the plugin, or Theme Customization still references `/css/modern-dark.css.dsp` and the split login page, and the gadgets point to files that no longer exist:

1. Log in as **System**, open **Theme Configuration**, turn off the split-screen login and any dark mode or gadgets of the System tenant, and press Save. Do this first: a gadget registered in System shows checked and disabled in the tenant forms.
2. Log in to each tenant that uses the plugin, open **Theme Configuration**, turn off dark mode in every scope and the three gadgets, and press Save. These records belong to the tenant, so a save in one tenant does not clean the others.
3. The form only handles gadgets for every role and user. If you registered one of them by hand for a role or a user, set that record inactive in the **Dashboard Content** window (Zul File Path starting with `/zul/sop/`). Check this window in System and in each tenant where you registered such a gadget, because each login only shows the records of its own tenant.
4. Log in as **System** again and, in the **Menu** window, set the **Theme Configuration** entry inactive. Its form class goes away with the bundle, so the entry would only show an error. Set it active again if you install the bundle later.

Then remove the bundle and restart the server. The theme goes back to the standard `iceblue_c`. The form, the messages and the remaining configuration records stay in the database.
