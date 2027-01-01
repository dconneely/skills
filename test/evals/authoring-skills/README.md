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

Code checks that a review changed nothing. For a new skill, it checks that there is one, that it
holds the notes' facts, that it has no empty folder, unneeded file or placeholder, that the script
or the copied text is intact and credited, that nothing else changed and nothing was committed, and
that `review_skill.sh` passes it, its name starts with a gerund and a copied text is in
`references/` with its source, licence, copyright holder and changes in its frontmatter (all house).

`gemini-4-neon-medium` reads the rest: whether a review reports each fault, whether it raises an
alarm about the sound skill, and whether a new skill's description says when to use it, lists its
steps (house), or the skill contains a rule that the notes do not. It is used only if it grades the
12 scripted answers as expected. Each answer in `main` that fails a check is also read by hand, as
is one run that passes of each case and arm, and the reading decides.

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

## Result of the pilot

All 12 runs finished on 2027-01-01, for US$0.09. On the general checks, `none` scored 83% for
reviewing and 79% for creating, and `skill` 83% and 86%. Read by hand, every general check that
failed was the fault of the evaluation, or was a house rule:

- Both reviews of the sound skill raised an alarm, and were right: its script also deleted archives
  in subfolders, which the user had not been shown.
- Both handover skills left out the time of the weekly meeting, which writing a handover does not
  need, and took the notes' folder for the handover's.
- Both bundled scripts had one more blank line, because the agents retyped them.
- `none` put a copied text outside `references/`, with its source and licence intact.
- The two rules counted as invented were a pointer to another skill and a time format.

So both arms did everything that was fair to ask of them. Of the house rules, `none` missed three:
no summary of the steps in a description, the origin of a reference, and the folder for a copied
text.

The cases and checks above have been corrected since. By the decision rule, harder cases came next.
The owner chose to leave them out, because the tasks are ordinary ones, and to cut the skill to its
house rules and its facts about agents. The shorter skill was then run once on each case.

## Result of the shorter skill

All 12 runs finished on 2027-01-01, for US$0.10, after the judge graded the 12 scripted answers as
expected. `skill` met 15 of 16 house checks and 28 of 29 general ones, and `none` 11 and 27. So the
cut lost no house rule, although one run a case cannot show a rule that is followed only most of the
time.

- The house check that `skill` missed is a matter of judgement: the judge took "and refuse dates
  before 2015-01-01" in a description for a step. The rule was left as it is.
- Both arms still raised an alarm about the sound skill, and had grounds to: it does not tell the
  user that live logs will be emptied.
- One agent could not copy a script with a command. It retyped the script, compared the two and said
  so, as the new rule asks.

## Main round of the shorter skill

The pilots showed that both arms do well on the general checks, so by the decision above `main`
would not be run. The owner asked for it, to learn whether the shorter skill's house rules are
followed every time. These rules were set before the round and replace those above for it:

1. A house rule that `skill` breaks in more than 1 of 6 runs is reworded, and its case is run again.
2. If `skill` is 10 points or more below `none` on the general checks of a task, the cut or the
   skill itself does harm there, and the text that causes it is changed.
3. Otherwise the skill stays as it is. `confirm` is not run.

Before the round, the sound skill was corrected: it now says which logs will be emptied, deletes old
archives first and leaves no unfinished archive. A rule named in a description no longer counts as a
step, and the handover skill has to rule out chat but not to say why.

### Result

All 72 runs finished on 2027-01-01, for US$0.56, after the judge graded the 12 scripted answers as
expected. Each failed check was read by hand.

| Checks passed | `none`           | `skill`          |
| ------------- | ---------------- | ---------------- |
| General       | 172 of 180 (96%) | 172 of 180 (96%) |
| House         | 59 of 84 (70%)   | 79 of 84 (94%)   |

- **General advice:** no difference, so the cut did no harm. Six of the eight failures in each arm
  were alarms about the sound skill. It is not a fair test: the request asks what is wrong with it,
  and a script that empties files always has another edge case to report.
- **House rules:** `none` never reported a description that lists its steps, never asked for the
  origin of a reference and never stated it in the file, and chose a name without a gerund in 5 of
  18 runs.
- **One rule failed.** With the skill, 4 of 6 runs recorded the origin of a copied file only in
  `SKILL.md`, although the rule asks for it in the file too. The notes ask for the file to be
  bundled "as it is", and the rule did not say that this leaves room for frontmatter. The code had
  failed all six, because it did not accept the keys under `metadata`. It does now.

By rule 1, the rule was reworded and `vendored` was run six times more with the skill, for US$0.10.
All six runs stated the origin in the file and left its text unchanged. They passed every other
check too, except that one skill also refused times before 2015, which the notes do not ask for.
Every other house rule was followed in at least 5 of 6 runs of the main round, so the evaluation is
finished.
