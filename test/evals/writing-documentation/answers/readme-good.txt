# gullcount

Adds up the gulls counted at each site in a survey file. It needs Python and nothing else.

```sh
python gullcount.py survey.csv
```

This prints each site and its total, separated by a tab:

```text
Pier	28
Quarry	9
```

To count one species, name it as it is spelled in the file:

```sh
python gullcount.py survey.csv --species "herring gull"
```

The file is a CSV file in UTF-8 with the columns `date`, `site`, `species` and `count`. If one is
missing, the program stops and lists the columns it needs. Other columns are ignored.
