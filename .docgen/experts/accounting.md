# Expert: accounting (Doc_* classes)

## Goal
Explain which accounting facts a document creates, under which accounting schema settings, with which posting type, and which later document releases them.

## Read first
- `createFacts(MAcctSchema)` in the `Doc_*` class, every branch.
- Callers of its static helpers in other `Doc_*` classes (the release side).
- The `MAcctSchema` flags tested (`isCreate...`).

## Page outline (concept template)
1. Opening + version line.
2. `## How it works`: one table per branch: condition, posting type, debit account, credit account.
3. `## When the entries are released`: which document and helper reverses them.
4. `## Configuration`: the accounting schema flags and default accounts involved. Name flags as their getter (`isCreateSOCommitment`) since UI labels are Application Dictionary content.
5. `## Related pages`.

Mark sections 2 to 4 as a generated block (`id=accounting`).
