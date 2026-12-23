---
sidebar_position: 45
sidebar_label: For integrators
description: Reading path for developers who connect other systems to iDempiere or build a separate web or mobile app on its REST API.
tags: [development]
applies_to: all
last_reviewed: 2026-12-23
---
# Path for integrators

This path is for developers who connect another system to iDempiere, or build their own web or mobile app on top of it. It starts with choosing the interface and ends with a secured connection. Applies to all iDempiere versions.

## 1. Choose the interface

| You want to | Use |
| --- | --- |
| Connect another system, or build a separate app | The REST API plug-in. It is the recommended way to integrate |
| Keep an existing SOAP integration | [SOAP web services](../new-features/v14/soap-web-services-plugin.md), a separate plug-in since iDempiere 14 |
| Change or extend the built-in web client | A plug-in. See [Extend the web client](#extend-the-web-client) |

The REST API is a separate plug-in with its own [documentation site](https://bxservice.github.io/idempiere-rest-docs/).

## 2. Make a first call

1. [Run iDempiere with Docker](../operate/docker.md) to have a server to test against.
2. [Install the REST plug-in](../develop/plugins/distributing-plugins.md#install-via-p2-repository-recommended). The example command on that page installs it.
3. [Make a first call](https://bxservice.github.io/idempiere-rest-docs/docs/quickstart).
4. [Log in](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/authentication) and choose the Tenant, Role and Organization.

## 3. Work with data

- [Query records](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/crud-operations/querying-data): filter, sort and page.
- [Create](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/crud-operations/creating-data) and [update](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/crud-operations/updating-data) records.
- [Run processes and reports](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/processes), or [print a record](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/other-resources/print).
- [Webhooks](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/webhooks): get notified when something happens in iDempiere.
- [OpenAPI](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/configuration/openapi_support): a machine-readable description of the API.

## 4. Prepare for production

1. [Limit what the API user can access](https://bxservice.github.io/idempiere-rest-docs/docs/api-guides/configuration/role_access_control).
2. [Publish the API safely](../operate/install/post-installation.md): proxy, API gateway and passwords.
3. [Caching and the REST API](../develop/plugins/caching/caching-rest-api.md): why a changed lookup can be old for a moment.

## Extend the web client

The built-in web client is extended with plug-ins, not over the REST API. Set up the environment in the [path for developers](./for-developers.md) first.

- [Forms](../develop/plugins/plugin-forms.md): add your own screens.
- [Dashboard panels](../develop/plugins/plugin-dashboard-panels.md): add content to the home screen.
- [Field editors](../develop/plugins/plugin-editor-factory.md): change how a field is edited.
