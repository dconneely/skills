---
ownership: authored
adaptedFrom: https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
license: MIT
copyright: "GitHub, Inc."
modified: "Adapted the incremental update workflow, component change classes and threat status values, adding drift-only reporting and control-independence checks. Full terms in ../LICENCE."
---

# Keeping the Model Current

Read this when a threat model already exists: to update it after changes, or to review a change
against it.

## Contents

- What makes a model stale
- Updating a model incrementally
- Reviewing a change against the model
- Reporting drift

## What Makes a Model Stale

A threat model describes one revision of the system. Record that revision in its scope section: a
release tag or commit subject with the full commit SHA, or a design document version. The SHA is
what `git diff` compares against later; the tag or subject says what that revision was, without a
lookup. A model needs updating when a change does any of these:

- adds, removes or moves an entry point, an external integration, a data store or a component;
- changes where a trust boundary lies, or what crosses it;
- changes authentication, authorisation, session or token handling, or tenancy;
- starts collecting, sharing or keeping a new kind of personal or sensitive data;
- removes, weakens or moves an existing control, or changes its configuration;
- adds a model, an agent, or a tool an agent can call;
- changes the build, release or deployment path, or who can change them.

Formatting, comments, tests that do not change behaviour, and documentation do not.

## Updating a Model Incrementally

1. Read the existing model and note the revision it describes.
2. List what changed since then: `git diff --stat <recorded-revision>..HEAD`, then read the diffs of
   the files that implement each component and control in the model.
3. Classify each component as unchanged, modified, moved, removed, or new. A component whose change
   is not security-relevant, by the list above, is unchanged.
4. For each modified or new component, rerun STRIDE, and LINDDUN where it applies, and check every
   control the model says it has. For a removed component, mark its threats and controls as removed
   rather than deleting them.
5. Look for components that existed at the recorded revision but are missing from the model. Add
   them, and note that the earlier model had a gap.
6. Update each threat's status: new, still present, changed, mitigated, or removed. Keep every
   existing ID; give new threats and controls the next unused ID.
7. Recheck the two-control rule for every high or critical threat, since a change elsewhere can
   remove a control that a threat relied on.
8. Update each action's status from evidence, as in
   [acting-on-the-model.md](acting-on-the-model.md#tracking-progress), and add actions for new gaps.
9. Record the new revision and a short change summary at the top of the document.

## Reviewing a Change Against the Model

For a pull request or a design change, without rewriting the model:

- Find the threats and controls whose components the change touches.
- For each control, check the change keeps it in place and on every path. A new route that skips the
  middleware that enforces a control removes that control for the route.
- For each new entry point, boundary crossing or data flow, list the STRIDE categories it raises,
  and whether existing controls cover them.
- Report a high or critical threat that now has fewer than two independent controls as a finding,
  even when no exploitable bug is present. That is the gap a bug-hunting review is designed to
  ignore.

## Reporting Drift

When the skill runs with no task and a model exists, report without editing:

1. The revision the model describes, and how many commits and which components have changed since.
2. Changes that make the model stale, by the list above, each with the threats and controls it
   affects.
3. Controls the model says exist that cannot now be found in the code.
4. High or critical threats that have lost a control, and so may now be single points of failure.

Then offer to update the model.

## Sources

- GitHub, [`threat-model-analyst` skill][github-tm]: the incremental update workflow, component
  change classes and threat status values, adapted here.

[github-tm]:
  https://github.com/github/awesome-copilot/tree/cb64ad12e32737ae764becd6885462e9b4c7cb00/skills/threat-model-analyst
