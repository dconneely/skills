"""How far each file has been imported."""

SCHEMA = "CREATE TABLE IF NOT EXISTS progress (file TEXT PRIMARY KEY, lines INTEGER NOT NULL)"


def lines_done(db, file):
    db.execute(SCHEMA)
    row = db.execute("SELECT lines FROM progress WHERE file = ?", (file,)).fetchone()
    return row[0] if row else 0


def set_lines_done(db, file, lines):
    with db:
        db.execute("INSERT OR REPLACE INTO progress VALUES (?, ?)", (file, lines))
