# parcels

Follows the parcels of a shop from the files that its carriers send.

- `swift.py` and `norrland.py` read the files of the two carriers. `codes.py` lists the events that
  can happen.
- `importer.py` imports a file into the database, which `store.py` looks after. `progress.py` keeps
  how far each file has been imported.
- `status.py` answers customers, and lists the parcels that need attention.

A file is imported in batches of 500 lines. If an import stops, run it again with the same file: it
goes on after the last batch that was saved, and no event is lost. Carriers send some events a
second time, in the same file or a later one, and these are left out.
