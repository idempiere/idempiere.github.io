---
sidebar_position: 1
sidebar_label: Overview
description: Develop for iDempiere with OSGi plug-ins, 2Pack and the Application Dictionary, plus a technical reference of core documents.
tags: [development]
applies_to: all
last_reviewed: 2026-11-20
---
# Develop

This area is for developers who extend iDempiere. You build plug-ins on top of the core, describe data and screens in the Application Dictionary, and ship configuration with 2Pack. Applies to all iDempiere versions.

New to iDempiere development? Follow the [path for developers](../start-here/for-developers.md).

## Set up your environment

- [Install development prerequisites](./setup/manual-install/install-development-prerequisites.md), then follow the [manual install](/docs/develop/setup/manual-install) pages in order.
- [Fast Linux development setup](./setup/fast-linux-dev-setup.md): a scripted alternative.
- [Building iDempiere without Eclipse](./setup/manual-install/building-idempiere-without-eclipse.md)

## Tutorials

[Creating a new window](./creating-windows.md) takes you from the table and its columns to the window and menu entry.

## How-to guides

Plug-in services, one page each:

- [Processes](./plugins/plugin-process.md), [callouts](./plugins/plugin-callouts.md), [event handlers](./plugins/plugin-eventhandler.md) and [model validators](./plugins/plugin-modelvalidator.md)
- [Model factory](./plugins/plugin-modelfactory.md), [document factory](./plugins/plugin-doc-factory.md), [forms](./plugins/plugin-forms.md) and [field editors](./plugins/plugin-editor-factory.md)
- [Tax provider](./plugins/plugin-tax-provider-factory.md), [product pricing](./plugins/plugin-product-pricing.md) and [credit management](./plugins/plugin-credit-manager-factory.md)
- [Dashboard panels](./plugins/plugin-dashboard-panels.md), [WebUI themes](./plugins/plugin-webui-themes.md) and [server push](./plugins/plugin-server-push.md)

Cache data:

- [Caching examples](./plugins/caching/caching-examples.md), [best practices](./plugins/caching/caching-best-practices.md) and [troubleshooting](./plugins/caching/caching-troubleshooting.md)

Build, run and ship:

- [Running plug-ins locally](./plugins/plugin-running-locally.md) and [building with Maven](./plugins/plugin-maven-build.md)
- [Distributing and installing plug-ins](./plugins/distributing-plugins.md) and the [Extension Registry](./plugins/extension-registry-contributing.md)
- [2Pack](./2pack/packin-packout-guide.md), [automatic pack in](./2pack/automatic-external-packin.md) and [scripts in 2Pack](./2pack/run-script-with-2pack.mdx)

Test:

- [Testing plugins](./testing/testing-plugins.md), [running core tests](./testing/core-tests/running-core-tests.md) and [writing core tests](./testing/core-tests/writing-core-tests.md)
- [Manual testing](./testing/manual-testing.md) and [end-to-end browser testing](./testing/end-to-end-ui-testing.md)

## Concepts

- [Developing plug-ins without affecting the core](./plugins/developing-plugins.md)
- [How iDempiere uses OSGi](./plugins/osgi/osgi-in-idempiere.md) and [OSGi background](./plugins/osgi/osgi-background.md)
- [How caching works](./plugins/caching/caching-overview.md)
- [What is a 2Pack?](./2pack/what-is-2pack.md)
- [Testing overview](./testing/testing-overview.md)
- [Sales Order lifecycle](./reference/sales/sales-order-lifecycle.md) and [Sales Order accounting](./reference/sales/sales-order-accounting.md)

## Reference

- [OSGi glossary](./plugins/osgi/osgi-glossary.md)
- [Technical reference](/docs/develop/reference): core documents and tables, generated from the source code.
- [System Configurator](../configure/system-configurator.md)

## Related areas

- [Contribute](../contribute/index.md) to change the core itself.
- [Migration notes](/docs/migration-notes) for API changes between versions.
