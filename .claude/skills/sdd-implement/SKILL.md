---
name: sdd-implement
description: SDD workflow. Implement an approved spec or change request.
argument-hint: [feature-name]
user-invocable: true
disable-model-invocation: true
---
Read CLAUDE.md and specs/$ARGUMENTS.md

Confirm the spec status is Approved before doing anything.
If status is not Approved, stop and tell the developer.

If Approved, implement exactly what the spec says.
Flag any deviation before making it and wait for confirmation.
Make changes incrementally, not all at once.

After implementation is complete, run these steps in order.

STEP 1: Update the spec file.
- Set status to Implemented
- Fill Implementation Notes with:
  - What was done (keep it brief, one or two lines for small fixes)
  - Any deviations from the plan and why
  - Any follow-up tasks or known limitations that affect future work
  - Skip sections that have nothing meaningful to say
- Never write implementation notes to CLAUDE.md. They belong
  only in the spec file under Implementation Notes.
- Change Request History is only for changes made after a spec
  was Approved or Implemented. If the developer refined the
  Proposed Change while status was still Draft, that is not a
  change request. Do not record it as one.

STEP 2: Review every file in .claude/rules/
- Only update a rules file if something actually changed that affects it
- If nothing changed, say nothing. Do not list files that were checked
  and had no changes. Silence means nothing changed.

STEP 3: Review CLAUDE.md
- Only update if something actually changed
- If nothing changed, say nothing
- Never add implementation notes here

STEP 4: Report to the developer
- One short paragraph summary only
- Only mention files that were actually changed
- If the context window has grown large during this session due to
  many files read or long discussion, add this note at the end:
  "Context is getting large. Consider running /compact or starting
  a fresh session with /clear before the next task for cleaner results."