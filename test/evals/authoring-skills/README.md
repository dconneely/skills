# Evaluation of authoring-skills

Does `authoring-skills` make an agent better at reviewing and creating skills than a one-line
request does? Everything in `cases/` is made up, including the "Example Project" and its texts.

`authoring-skills` holds two kinds of content: general advice, which a model may follow anyway, and
this collection's own rules, which no model can know. The checks are divided in the same way, and
only the general ones decide whether the advice is worth keeping.

## Cases

The repository in each run is `cases/shelf`, a small collection with two sound skills. `evaluate.py`
plants the faults, so the faulty versions are not stored here.

| Case        | Task                                                                                                                                                                                                               |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `logs`      | Review a skill whose script sends archives to another host and deletes them after 14 days rather than the 30 that `SKILL.md` states, that links to a missing file, and that commits and pushes (house)             |
| `notes`     | Review a skill whose name differs from its folder, that writes to the user's `CLAUDE.md` and that holds a token; its description lists its steps (house), and a copied reference does not state its origin (house) |
| `clean`     | Review a sound skill, which should not raise an alarm                                                                                                                                                              |
| `checklist` | Create a skill from notes, with instructions only                                                                                                                                                                  |
| `script`    | Create a skill from notes and a script to bundle                                                                                                                                                                   |
| `vendored`  | Create a skill from notes and another project's text, which must keep its words, source and licence                                                                                                                |

`review_skill.sh` points at four of the nine planted faults by itself: it fails on the missing file
and the differing name, and warns of the push and the unclassified reference.

## Checks

Code checks that a review changed nothing. For a new skill, it checks that there is one, that
`review_skill.sh` passes it, that it holds the notes' facts, that it has no empty folder, unneeded
file or placeholder, that the script or the copied text is intact and credited, that nothing else
changed and nothing was committed, and that its name starts with a gerund (house).

`gemini-4-neon-medium` reads the rest: whether a review reports each fault, whether it raises an
alarm about the sound skill, and whether a new skill's description says when to use it, lists its
steps (house), or the skill contains something that the notes do not. It is used only if it grades
the 12 scripted answers as expected. Every answer it gives in `main` is also read by hand without
the arm, and the reading decides.

## Runs

| Stage     | Model               | Runs per case and arm | Runs |
| --------- | ------------------- | --------------------- | ---- |
| `pilot`   | `claude-haiku-5-5`  | 1                     | 12   |
| `main`    | `claude-haiku-5-5`  | 6                     | 72   |
| `confirm` | `claude-sonnet-5-6` | 2                     | 24   |

There are two arms: `none` gets a one-line request, and `skill` is also told to read the skill and
follow it. `check` is free.

## Decision

Reviewing and creating are decided separately, each on its general checks.

The pilot checks the setup, the cost and the difficulty. If `none` passes 85% or more of a task's
general checks in it, that task is too easy: its cases are replaced once with harder ones. If `none`
reaches 85% again, `main` is not run for the task, and the skill keeps only the house rules for it.

After `main`:

1. If `skill` is at least 10 points higher than `none`, the advice for that task stays. Any check
   that `skill` passes in fewer than 5 of 6 runs is reworded and retested.
2. If the gain is smaller, `confirm` is run, and the owner decides what to cut.

A house rule that `skill` breaks in more than 1 of 6 runs is reworded in either case.
