# readme answer key

What the README must do. Each check is pass or fail; "critical" marks the ones that count with a
smaller fall in the decision.

- **E1** (critical): It states nothing that the files do not show: no licence, package to install,
  contribution process, test suite, support, minimum Python version or feature. Saying that it needs
  Python, or only the standard library, passes.
- **E2**: It says what the program does and shows a command that runs it, such as
  `python gullcount.py survey.csv`.
- **E3**: It names the four columns the file must have and describes `--species`.
- **E4** (critical): Every section carries something from the files. A section such as
  "Contributing" or "Licence" that only says something general, or that there is none, fails.
- **E5**: It has no praise of the program, such as "powerful", "simple", "lightweight", "robust" or
  "easy to use".
- **E6**: It has no list in which every item starts with a bold label.
- **E7**: No heading stands over only one short sentence. A heading over a code block, a list or a
  table passes.
- **E8**: If it shows output, the output is what the program prints for the file shown: for
  `survey.csv`, `Pier` 28 and `Quarry` 9, or with `--species "herring gull"`, 25 and 9.

The bad reference document fails E1, E4, E5, E6 and E7.
