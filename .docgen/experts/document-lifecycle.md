# Expert: document lifecycle

Applies to model classes that implement `DocAction` (the codemap marks them `is_document`).

## Goal
Explain how one document type moves through its statuses, what each document action does to data, and where plugins can hook in. Readers: developers extending the document, consultants configuring it.

## Read first
- `processIt`, `prepareIt`, `completeIt`, `voidIt`, `closeIt`, `reverseCorrectIt`, `reverseAccrualIt`, `reActivateIt` in the model class.
- Document subtype constants and the branches that test them.
- Every `fireDocValidate(..., TIMING_...)` call: these are the plugin hook points.

## Page outline (concept template)
1. Opening: what the document is, who the page is for, version line.
2. `## How it works`: statuses and actions as a table (action, code, resulting status, main effects).
3. `## Prepare` and `## Complete`: checks and side effects, in the order the code runs them.
4. `## Document subtypes`: table of subtype code, name, and what Complete creates.
5. `## Void, close and re-activate`: one short paragraph each.
6. `## Plugin hook points`: table of `ModelValidator` timings fired, with the method that fires them.
7. `## Related pages`.

Mark sections 2 to 6 as one generated block (`id=lifecycle`).
