"""Count gulls from a survey file."""

import argparse
import csv
import sys

COLUMNS = {"date", "site", "species", "count"}


def tally(rows, species=None):
    """Add up the counts for each site, for one species or for all of them."""
    totals = {}
    for row in rows:
        if species is None or row["species"] == species:
            totals[row["site"]] = totals.get(row["site"], 0) + int(row["count"])
    return totals


def main():
    parser = argparse.ArgumentParser(prog="gullcount.py", description=__doc__)
    parser.add_argument("file", help="CSV file with the columns date, site, species and count")
    parser.add_argument("--species", help="count only this species, spelled as in the file")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not COLUMNS <= set(reader.fieldnames or []):
            sys.exit(f"{args.file}: needs the columns {', '.join(sorted(COLUMNS))}")
        for site, total in sorted(tally(reader, args.species).items()):
            print(f"{site}\t{total}")


if __name__ == "__main__":
    main()
