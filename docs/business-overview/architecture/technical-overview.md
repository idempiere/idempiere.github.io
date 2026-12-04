---
sidebar_position: 1
description: "A short summary of the iDempiere technology stack, the database choice, workflow and business process management, and the deployment tiers."
tags: [functional, architecture]
applies_to: "14"
last_reviewed: 2026-11-21
---
# Technical overview

This page summarizes how iDempiere is built and deployed, for evaluators and for anyone planning an installation. Applies to iDempiere 14.

<!-- Review: pending, against iDempiere 14 (Norbert Bede). Source: "Compiere Overview" by ADAXA Pty Ltd (2003-2005), contributed by the ADAXA community and used with the approval of Steven (ADAXA) given to Norbert Bede. -->

iDempiere is web based and runs from a single server up to a cluster. The functionality is designed for global use, with several languages, currencies and accounting schemas.

You can change the structure of accounting and other business information at any time, even in production. Reports and analyses are views on the detailed transactions, so they can change quickly too.

## Technology stack

iDempiere is a Java application built on OSGi:

- **Server:** the core and every extension are OSGi bundles (plug-ins) that run in Eclipse Equinox, with an embedded Jetty web server. No separate application server is needed.
- **User interface:** the ZK Web UI in a browser, generated at runtime from the Application Dictionary. Nothing is installed on the user's computer.
- **Database:** PostgreSQL or Oracle.
- **Integration:** a REST API, available as a plug-in.

For the supported versions, see [Install prerequisites](../../basic-installation/installing-for-execution/install-prerequisites.md). For how plug-ins work, see [Developing plug-ins without affecting the core](../../basic-development/plugin-development/developing-plugins.md).

<!-- TODO: link the detailed technology stack page once it exists. -->

## Database

iDempiere generates its SQL statements and checks them against the data access rules of the user's Role. A conversion layer then translates the SQL for the target database. New releases are therefore available on all supported databases at the same time.

| Database | Notes |
| --- | --- |
| PostgreSQL | Open source, no licence fee. Used in the installation guides and the most common choice |
| Oracle | Needs an Oracle licence |

When you choose, consider:

- **Cost:** the licence and the people who can run it.
- **Stability and availability:** running for long periods without maintenance, recovering from crashes, backups and fail-over for 24/7 use.
- **Performance and scalability:** tuning tools, function indexes, use of several CPUs and clustering.

Choose a database that the people supporting your installation know well. Database problems are easily mistaken for iDempiere errors.

## Workflow and business processes

Workflow usually means "steps involving people". Business process management means "workflow and system activities". iDempiere covers both, based on the Workflow Management Coalition and OMG standards.

The workflow engine is not added on top of the application. It is the core transaction management, so every process can use workflow and can be extended.

### Types of workflow

| Type | Starts | Example |
| --- | --- | --- |
| General workflow | From the menu, by a user | Step-by-step guidance, such as the setup wizards |
| Document process workflow | When a document is processed | Approval of a Purchase Order above a certain value |
| Document value workflow | When a record meets a user-defined condition | Credit and pricing approval for a new customer |

### Nodes and transitions

A workflow node (step) runs one action:

| Action | Does |
| --- | --- |
| Automatic process | Runs a process, report, task, workflow or document action |
| User action | Opens a window or form where the user confirms completion |
| Set variable | Sets a column to a constant or a variable |
| User choice | Asks for a choice, such as an approval, or a list selection |
| Wait (sleep) | Waits, also used for start and end nodes |

Transitions between nodes can have conditions. Several transitions from one node run in parallel.

### Approvals, priority and escalation

- Use your own approval hierarchy or the Organization hierarchy.
- The person responsible for a node can be a specific user, the user who started the workflow, a role, or the supervisor of an Organization. Each node can have a different responsible person.
- Dynamic priorities support call centre routing and priority-based customer support.
- Escalation rules act on inactivity and alert the responsible person or the supervisor.

## Deployment

| Component | What it is |
| --- | --- |
| Web client | The ZK Web UI in a browser. Nothing to install on the user's computer |
| iDempiere server | The OSGi runtime with embedded Jetty. It serves the web client and the APIs, and runs server processes such as the Scheduler and the Accounting Processor |
| Database server | PostgreSQL or Oracle |
| Integrations (optional) | External systems use the REST API plug-in or the SOAP web services plug-in |

<div className="diagram">

![Users work in a browser with the ZK Web UI over HTTPS. External systems use the REST API. The iDempiere server, an OSGi runtime with embedded Jetty, talks to the PostgreSQL or Oracle database over JDBC. Further servers can join a cluster that shares its cache through Hazelcast or Redis.](/img/docs/business-overview/deployment-tiers.svg)

</div>

- The server components run wherever a supported Java runtime is available: physical servers, virtual machines, cloud servers or containers. See [Installing from installers](../../basic-installation/installing-for-execution/installing-from-installers.md) and [Docker](../../basic-installation/docker.md).
- The iDempiere server can share a machine with the database or run on its own.
- For more users or higher availability, run several iDempiere servers in a cluster behind a load balancer. They share their cache through Hazelcast or Redis.
- The browser connects over HTTPS. The server reaches the database over JDBC.

<!-- TODO: verify — link a page on clustering and load balancing when one exists. -->

## Related pages

- [Application architecture](./application-architecture.md)
- [Customization and interfaces](./customization-and-interfaces.md)

<div className="source-credit">

**Source:** adapted from the "Compiere Overview" by ADAXA Pty Ltd (2003 to 2005), contributed by the ADAXA community. Compiere is the predecessor of iDempiere. Used with permission for this project.

</div>
