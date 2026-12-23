# Expert: extension points (callouts, factories, validators, event handlers)

## Goal
List what a class contributes at run time and what it changes, so a developer can predict side effects or replace it.

## Read first
- Each public callout method: the fields it reads from context and the fields it sets (`mTab.setValue`).
- How the class is registered (Application Dictionary `AD_Column.Callout`, `IColumnCallout` factory, annotation).

## Page outline (reference template)
1. Opening: which class, what it serves, version line.
2. `## Callout methods`: table of method, what it does, fields it sets. Base "fields it sets" on `mTab.setValue` calls only.
3. `## How the methods are attached`: state plainly that column assignments live in the Application Dictionary and are not visible in code.
4. `## Override or extend`: link to the existing plug-in callout how-to page.
5. `## Related pages`.

Mark sections 2 and 3 as a generated block (`id=callouts`).
