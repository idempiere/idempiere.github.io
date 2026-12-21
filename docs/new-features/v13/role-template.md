---
sidebar_label: Role Template
sidebar_position: 19
description: Rename Master Role to Role Template and manage reusable role templates in a dedicated Role Template window.
tags:
  - user-experience
  - security
applies_to: ">=13"
last_reviewed: 2026-12-21
---

# Role template window

**Goal:** User Experience  
**Developer:** [Heng Sin Low](https://github.com/hengsin)  
**Feature Ticket:** [IDEMPIERE-6697](https://idempiere.atlassian.net/browse/IDEMPIERE-6697)  
**Version:** iDempiere 13

## The problem

Previously, reusable role definitions were called **Master Role** and were maintained inside the same **Role** window as regular user roles. This caused two usability issues:

- The term **Master Role** did not clearly describe its purpose as a reusable template of permissions that cannot be assigned directly to users.
- The **Role** window mixed regular roles and template roles in a single tab, relying on display logic on fields and subtabs to hide options that did not apply when **Master Role** was checked. In addition, the **User Level** column was mandatory even though template roles do not use it.

## What changed

### Renamed terminology

- The **Master Role** (`IsMasterRole`) element, column, field, process parameter, and info column labels are renamed to **Role Template**.
- The **Included Role** (`Included_Role_ID`) element, column, and field labels are renamed to **Included Role Template**.
- In the **Role** window, the **Included roles** subtab is renamed to **Included role templates**.

### New role template window

A dedicated **Role Template** window is available at **System Admin > General Rules > Security > Role Template**:

- The main **Role** tab filters records with `AD_Role.IsMasterRole='Y'`.
- The **Role Template** (`IsMasterRole`) field is hidden and defaults to `Y`, so every new record created in this window is saved as a Role Template.
- Only fields relevant to Role Templates are shown: **Tenant**, **Organization**, **Name**, **Description**, **Manual**, **Active**, and **Predefined Context Variables** (advanced field). Fields that only apply to assignable user roles (such as **User Level**, approval limits, and organization access options) are excluded.
- Only subtabs relevant to Role Templates are included:
  - **Window Access**
  - **Process Access**
  - **Form Access**
  - **Info Access**
  - **Workflow Access**
  - **Task Access**
  - **Document Action Access**
  - **Document Status Access**
- Subtabs that do not apply to Role Templates (**Org Access**, **User Assignment**, and **Included role templates**) are omitted.

![Role template window](/img/docs/new-features/v13/role-template-window.png)

### Updated role and role data access windows

- **Role** window: The main **Role** tab now filters records with `AD_Role.IsMasterRole='N'`. The **Role Template** (`IsMasterRole`) field is hidden and defaults to `N`, and conditional display logic based on `IsMasterRole` is removed from fields and subtabs. The **User Level** field remains mandatory on this tab.
- **Role Data Access** window: The **Role** tab is now read-only (no record insertion or editing) and displays a read-only **Role Template** field so administrators can distinguish regular roles from Role Templates when configuring data access rules.
- **Zoom conditions:** Two Zoom Conditions on `AD_Role` ensure that zooming to a regular role (`IsMasterRole='N'`) opens the **Role** window, while zooming to a Role Template (`IsMasterRole='Y'`) opens the **Role Template** window.

## How to set it up

### Create a role template

1. Log in as System Administrator (for templates shared across Tenants) or as a Tenant Administrator (for Tenant-specific templates).
2. Open the **Role Template** window (**System Admin > General Rules > Security > Role Template**).
3. Create a new record and enter a **Name** and optional **Description**.
4. Save the record.
5. Configure permissions on the access subtabs, such as **Role Template** => **Window Access**, **Process Access**, **Form Access**, **Info Access**, **Workflow Access**, **Task Access**, **Document Action Access**, and **Document Status Access**.

### Include a role template in a role

1. Open the **Role** window (**System Admin > General Rules > Security > Role**).
2. Select the regular Role that should inherit permissions.
3. Go to the **Role** => **Included role templates** subtab.
4. Create a new record, set **Sequence**, and select the template in **Included Role Template**.
5. Save the record. Users assigned to this Role must re-login or run **Cache Reset** for access changes to take effect.

![Include role templates](/img/docs/new-features/v13/include-role-templates.png)

## Technical notes

- **Database and column changes:** `AD_Role.UserLevel` is now nullable (`IsMandatory='N'` in `AD_Column`), while the **User Level** field in the **Role** window stays mandatory (`IsMandatory='Y'` in `AD_Field`).
- **Model validation (`MRole.beforeSave`):** `org.compiere.model.MRole` skips **User Level** validation when `isMasterRole()` is `true`. For non-template roles, `MRole.beforeSave` enforces that `UserLevel` is populated and prevents non-System Tenants from setting `UserLevel` to System.
- **Backward compatibility:** Physical column names (`AD_Role.IsMasterRole`, `AD_Role_Included.Included_Role_ID`) and Java APIs (`MRole.isMasterRole()`) are unchanged.

## Migration impact

- Existing Master Role records (`AD_Role.IsMasterRole='Y'`) are preserved and automatically appear in the new **Role Template** window instead of the **Role** window.
- Manual roles that need to create or maintain Role Templates must be granted **Window Access** to the new **Role Template** window.
- Existing queries, reports, and plug-ins that reference `AD_Role.IsMasterRole` or `MRole.isMasterRole()` continue to work without changes.

## See also

- [Role Inheritance](/docs/new-features/v1.0/role-inheritance)

## Related tickets

- [IDEMPIERE-6697](https://idempiere.atlassian.net/browse/IDEMPIERE-6697)
- [IDEMPIERE-6805](https://idempiere.atlassian.net/browse/IDEMPIERE-6805)
