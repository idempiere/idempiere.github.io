---
sidebar_position: 40
sidebar_label: For developers
description: Reading path for developers who extend iDempiere with plug-ins, from the development setup to services, 2Pack and the technical reference.
tags: [development]
applies_to: all
last_reviewed: 2026-11-20
---
# Path for developers

This path is for Java developers who extend iDempiere. It covers the development environment, the plug-in model, the main extension services and how to ship your work. Applies to all iDempiere versions.

iDempiere is built on OSGi. You add behaviour in plug-ins and leave the core unchanged, so your code survives upgrades.

## 1. Set up your environment

1. [Install development prerequisites](../develop/setup/manual-install/install-development-prerequisites.md): Ubuntu, PostgreSQL, git, OpenJDK and Eclipse.
2. [Download the code](../develop/setup/manual-install/download-the-code.md) and [set up Eclipse](../develop/setup/manual-install/setting-up-eclipse.md).
3. [Import the database](../develop/setup/manual-install/importing-db-seed-manually.md) and [configure iDempiere within Eclipse](../develop/setup/manual-install/configuring-idempiere-within-eclipse.md).
4. [Run iDempiere within Eclipse](../develop/setup/manual-install/running-idempiere-within-eclipse.md).

Prefer scripts? See [Fast Linux development setup](../develop/setup/fast-linux-dev-setup.md).

## 2. Understand the platform

1. [How iDempiere uses OSGi](../develop/plugins/osgi/osgi-in-idempiere.md) and the [OSGi glossary](../develop/plugins/osgi/osgi-glossary.md).
2. [Developing plug-ins without affecting the core](../develop/plugins/developing-plugins.md).
3. [Creating a new window](../develop/creating-windows.md): tables, columns and windows in the Application Dictionary.

## 3. Build your first plug-in

1. [Developing plug-in processes](../develop/plugins/plugin-process.md)
2. [Developing plug-in callouts](../develop/plugins/plugin-callouts.md)
3. [Developing plug-in event handlers](../develop/plugins/plugin-eventhandler.md)
4. [Using IModelFactory](../develop/plugins/plugin-modelfactory.md)
5. [Running plug-ins locally](../develop/plugins/plugin-running-locally.md)
6. [Testing plugins](../develop/testing/testing-plugins.md)

Use [declarative service annotations](../develop/plugins/annotations-instead-xml.md) instead of XML where your version supports them.

## 4. Look up how core works

- [Sales Order lifecycle](../develop/reference/sales/sales-order-lifecycle.md): document statuses, actions and the plug-in hook points.
- [System Configurator](../configure/system-configurator.md): settings your code can read.

## 5. Ship your plug-in

1. [Building plug-ins with Maven](../develop/plugins/plugin-maven-build.md)
2. [Using 2Pack to set up your plug-in](../develop/2pack/packin-packout-guide.md)
3. [Distributing and installing plug-ins](../develop/plugins/distributing-plugins.md)
4. [Contributing an extension to the registry](../develop/plugins/extension-registry-contributing.md)

## Where to go next

- To connect another system instead of writing a plug-in, see the [Path for integrators](./for-integrators.md).
- To change the core itself, follow the [Path for contributors](./for-contributors.md).
- Check [Migration notes](/docs/migration-notes) for API changes before you upgrade your plug-ins.
