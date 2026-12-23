---
sidebar_position: 1
sidebar_label: Overview
description: Start page for the iDempiere documentation. Find the reading path for your role and learn how the site is organized.
tags: [functional, development]
applies_to: all
last_reviewed: 2026-11-20
---
# Start here

import CardGrid from '@site/src/components/CardGrid';

iDempiere is an open source ERP, CRM and SCM system for small and medium businesses. This page helps you find the part of the documentation that fits your role and your task. Applies to all iDempiere versions.

## Choose your path

Each path is an ordered reading list for one role. Follow it from the top if you are new, or jump to the step you need.

<CardGrid items={[
  {label: 'Business users', title: 'Work with iDempiere', to: '/docs/start-here/for-business-users', description: 'Log in, find your way around windows and records, and learn the vocabulary.'},
  {label: 'Implementers', title: 'Set up iDempiere for a company', to: '/docs/start-here/for-implementers', description: 'Configure Tenants, translations, widgets and plug-ins for a customer.'},
  {label: 'Administrators', title: 'Install and run the server', to: '/docs/start-here/for-administrators', description: 'Install, secure, upgrade and keep an iDempiere server running.'},
  {label: 'Developers', title: 'Extend iDempiere', to: '/docs/start-here/for-developers', description: 'Set up a development environment and build plug-ins without changing the core.'},
  {label: 'Contributors', title: 'Improve iDempiere', to: '/docs/start-here/for-contributors', description: 'Report bugs, contribute code, translations and documentation.'},
  {label: 'Releases', title: 'What changed', to: '/docs/releases', description: 'New features, migration notes and changelogs for every version.'},
]} />

## How this site is organized

The site has one area per kind of work. Inside each area, pages are one of four types, so you can tell from the start what a page will give you.

| Page type | Use it when you want to | Example |
| --- | --- | --- |
| Tutorial | Learn by doing, step by step, with a guaranteed result | [Getting started](../use/getting-started.md) |
| How-to guide | Reach one specific goal you already have | [Install from the installers](../operate/install/installing-from-installers.md) |
| Concept | Understand how something works and why | [What is a 2Pack?](../develop/2pack/what-is-2pack.md) |
| Reference | Look up exact names, settings or options | [System Configurator](../configure/system-configurator.md) |

The areas are:

- **[Use iDempiere](../use/index.md)** for daily work in the web client.
- **[Configure and implement](../configure/index.md)** for setting up iDempiere for an organization.
- **[Install and operate](../operate/index.md)** for running the server.
- **[Develop](../develop/index.md)** for plug-ins, 2Pack and the technical reference.
- **[Contribute](../contribute/index.md)** for working on iDempiere itself.
- **[Releases](../releases/index.md)** for what changed between versions.

## New to iDempiere

Try iDempiere in your browser before you install anything. The demo systems use the GardenWorld sample company.

- [iDempiere 13 stable](https://demo.globalqss.com/webui/)
- [iDempiere 14 development build](https://test.idempiere.org/webui/)
- [iDempiere 14 development build with Oracle](https://test-oracle.idempiere.org/webui/)

Read [About the iDempiere documentation](./about-these-docs.md) for the project background and how this site relates to the [iDempiere wiki](https://wiki.idempiere.org).

## Get help

- Ask questions in the [iDempiere Mattermost](https://mattermost.idempiere.org/) or the [Google Group](https://groups.google.com/g/idempiere).
- Report bugs as described in [Bug reporting guidelines](../contribute/core/bug-reporting-guidelines.md).
- Found a problem on this page? Use the "Edit this page" link at the bottom.
