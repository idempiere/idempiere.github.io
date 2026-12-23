---
sidebar_position: 20
sidebar_label: For implementers
description: Reading path for consultants who set up iDempiere for a company, from a test system to configuration and go-live.
tags: [functional, configuration]
applies_to: all
last_reviewed: 2026-11-20
---
# Path for implementers

This path is for consultants and key users who set up iDempiere for an organization. It covers getting a system to work on, learning the configuration tools and preparing the system for its users. Applies to all iDempiere versions.

## 1. Get a system to work on

1. [Docker](../operate/docker.md): the fastest way to a running iDempiere for evaluation and workshops.
2. [Getting started](../use/getting-started.md) and [Window handling](../use/window-handling.md): learn the client the way your users will see it.
3. [System overview](../use/system-overview.md): the GardenWorld demo company is the reference for most examples on this site.

## 2. Configure the system

1. [System Configurator](../configure/system-configurator.md): the global settings in `AD_SysConfig` and what each key does.
2. [Translation and localization](../configure/localization/index.md): languages, translated printouts and country localization.
3. [Quick Info widgets](../configure/quick-info-widgets.md): ready-made information panels you can install as 2Packs.
4. [Fonts in print formats and reports](../configure/fonts-for-printing/index.md): choose and install fonts for printed documents.
5. [Available plug-ins](/docs/configure/available-plugins): community plug-ins that add functions without custom code.

## 3. Move configuration between systems

1. [What is a 2Pack?](../develop/2pack/what-is-2pack.md): how configuration is packaged and moved.
2. [Using 2Pack to transfer data](../develop/2pack/packin-packout-guide.md): export from a test system and import into production.

## 4. Prepare go-live and upgrades

1. [Install for production](../operate/install/install-prerequisites.md): what the administrator needs to set up.
2. [Upgrade guide](../operate/upgrade-guide.md): how to plan moves between versions.
3. [Migration notes](/docs/migration-notes): changes that need action when you upgrade.

## Where to go next

- When configuration is not enough, see [Path for developers](./for-developers.md).
- To understand a core document in depth, read [Sales Order lifecycle](../develop/reference/sales/sales-order-lifecycle.md).
