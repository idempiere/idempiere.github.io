---
sidebar_position: 30
sidebar_label: For administrators
description: Reading path for system administrators who install, secure, run and upgrade an iDempiere server.
tags: [installation, security]
applies_to: all
last_reviewed: 2026-11-20
---
# Path for administrators

This path is for system administrators and DevOps engineers who run iDempiere servers. It goes from a first installation to securing, operating and upgrading the server. Applies to all iDempiere versions.

## 1. Choose how to install

- [Docker](../operate/docker.md) for test, training and container-based setups.
- [Install from the installers](../operate/install/install-prerequisites.md) for a server on Ubuntu with PostgreSQL. Follow the pages in order.

## 2. Install the server

1. [Install prerequisites](../operate/install/install-prerequisites.md): Ubuntu, PostgreSQL and OpenJDK.
2. [Download the installer](../operate/install/downloading-installer.md): stable releases, daily builds and older versions.
3. [Install from the installers](../operate/install/installing-from-installers.md): create the user, install the server and import the database.
4. [Run iDempiere](../operate/install/running-idempiere-from-installers.md): start the server manually or as a service.

## 3. Secure and maintain

1. [Post installation](../operate/install/post-installation.md): the security steps to take before users log in, and how to apply updates.
2. [System Configurator](../configure/system-configurator.md): server-wide settings, including security-related keys.

## 4. Upgrade

1. [Upgrade guide](../operate/upgrade-guide.md): plan, test and run an upgrade between versions.
2. [Migration notes](/docs/migration-notes): breaking changes per version that need action.
3. [Release changelogs](/docs/release-changelogs): fixes included in each stable release.

## Where to go next

- Report security problems privately as described in [How to report a vulnerability](../contribute/core/how-to-report-a-vulnerability.md).
- Plug-ins are installed by administrators too. See [Distributing and installing plug-ins](../develop/plugins/distributing-plugins.md).
