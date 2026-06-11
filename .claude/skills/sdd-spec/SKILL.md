---
name: sdd-spec
description: SDD workflow. Create a draft spec for a brand new feature.
argument-hint: [feature-name]
user-invocable: true
disable-model-invocation: true
---
Read CLAUDE.md, specs/WORKFLOW.md, and specs/TEMPLATE.md.

Check if a spec already exists in specs/ for: $ARGUMENTS

If a spec already exists, stop and tell the developer.
For changes to existing features, use /sdd-change instead.

If no spec exists, before writing anything, scan the codebase
for any existing modules, models, services, or helpers that
this feature will touch or need to integrate with.
Note these findings as they will inform the spec.

Then create a new spec at specs/$ARGUMENTS.md using the template
in specs/TEMPLATE.md as the structure.

When filling the spec, only include sections that are actually
relevant to this feature. Skip any section that does not apply:
- Skip Design section if this feature has no UI changes
- Skip AI Prompts section if this feature does not involve AI calls
- Skip API Changes section if no endpoints are added or changed
- Skip Database Changes section if no schema changes are involved

Fill all included sections based on:
- The requirements or notes the developer has shared
- The product overview in CLAUDE.md
- The existing modules found in the codebase scan
- The design system in .claude/rules/design-system.md if UI is involved

Include all relevant existing files in the Affected Files
and Current State sections, even if they are not being
created from scratch.

Mark status as Draft.
Do not implement anything yet. Wait for approval.

While status is Draft, any revision to the Proposed Change section
is a normal edit. Replace content directly.
Do not add a Change Request History entry while status is Draft.
Change Request History is only for changes made after a spec has
been set to Approved or Implemented.