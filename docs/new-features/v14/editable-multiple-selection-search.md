---
sidebar_label: Editable Multiple Selection Search
sidebar_position: 9
description: New field type that selects several records in an Info Window and sends the values edited in its editable columns to the process.
tags:
  - functional
  - development
applies_to: ">=14"
last_reviewed: 2026-12-09
---

# Multiple selection with editable Info Window columns

**Goal:** Functional  
**Developer:** [Lucas Pultz](https://github.com/pultzlucas)  
**Feature Ticket:** [IDEMPIERE-7244](https://idempiere.atlassian.net/browse/IDEMPIERE-7244)  
**Version:** iDempiere 14

## The problem

A process parameter with the Chosen Multiple Selection Search reference opens an Info Window to select several records. The Info Window can have editable columns, but only the IDs of the selected records reach the process. The values the user types in the editable columns for each record are lost.

A process that needs a list of records plus a value for each record, such as a quantity or a new price, needed a custom form.

## What changed

A new reference, **Chosen Multiple Selection Search Editable**, of type Data Type:

1. The field opens the Info Window of the referenced table in multiple selection mode.
2. The Info Window columns with **Read Only** unchecked become editable on the selected rows.
3. Only the columns the user changed are kept, together with the selected records. A column changed back to its original value is not kept, and neither is a column changed to an empty (null) value, so the process cannot tell it from an unchanged column.
4. The field shows the edited values next to each record, for example `Oak_Oak Tree (Name: Oak Tree 2)`.
5. In the process class, the new `@ParameterEditable` annotation fills a map with the selected records and their edited columns.

## How to set it up

1. Log in as System Administrator and open the **Info Window** window.
2. Select the Info Window of the table, for example "Product Info".
3. Go to the **Info Column** subtab and uncheck **Read Only** on the columns the user can edit, for example "Search Key", "Name" and "Discontinued".
4. Open the **Report & Process** window and select the process.
5. Go to the **Parameter** subtab and create a parameter with the key column of the table, for example `M_Product_ID`.
6. Set **Reference** to **Chosen Multiple Selection Search Editable**.
7. Set **Length** large enough for the selected records and their edited values, for example 4000.

## How to use it

1. Open the process.
2. Click the search button of the parameter. The Info Window opens in multiple selection mode.
3. Select the records. The editable columns become editable on the selected rows.
4. Change the values in the editable columns and click **OK**.

   ![Product Info opened from the parameter, with "Oak" and "Elm" selected and the Name of "Oak" changed to "Oak Tree 2"](/img/docs/new-features/EditableMultipleSelection_InfoWindow.png)

5. The field shows the selected records with their edited values.

   ![Product parameter showing "Oak_Oak Tree (Name: Oak Tree 2)" and "Elm_Elm Tree"](/img/docs/new-features/EditableMultipleSelection_Field.png)

6. Run the process.

The field keeps the records already selected. Opening the Info Window again adds the new selection and its edited values to the field. A record that is already in the field and is selected again gets only the values edited this time, so selecting it again without editing clears its edited values. To remove a record from the field, click the x of its item.

## Technical notes

The parameter value is stored in `AD_PInstance_Para.P_String` in this format:

```text
ID[ColumnName:Value,ColumnName:Value];ID;ID[ColumnName:Value]
```

The column names are the column names of the Info Window columns. The reserved characters `\`, `;`, `,`, `[`, `]` and `:` are escaped with a backslash in the column names and values. For example, the Name `Oak, red` is stored as `123[Name:Oak\, red]`. The class `org.compiere.util.EditableMultiSelection` formats and parses this value, removing the escapes.

In the process class, declare the parameter with the `@ParameterEditable` annotation. It matches the class field with the process parameter using the same rules as `@Parameter`, and sets a map of record ID to a map of column name to value, in selection order:

```java
@ParameterEditable
private Map<String, Map<String, String>> p_M_Product_ID;

@Override
protected String doIt() throws Exception {
    if (p_M_Product_ID == null)
        return "No product selected";

    for (Map.Entry<String, Map<String, String>> selected : p_M_Product_ID.entrySet()) {
        int productId = Integer.parseInt(selected.getKey());
        String name = selected.getValue().get("Name"); // null when Name was not edited
        // ...
    }
    return "@OK@";
}
```

For the selection in the example above, the map is `{"123"={Name=Oak Tree 2}, "124"={}}`. A record selected without edits has an empty map.

When the parameter is empty, the field is not set and keeps its initial value.

## Migration impact

None. The new reference is opt-in. Existing references, Info Windows and processes keep their current behavior.

## Related tickets

- [IDEMPIERE-7244](https://idempiere.atlassian.net/browse/IDEMPIERE-7244)
