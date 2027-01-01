# parcels

Follows the parcels of a shop from the files that its carrier sends.

- `swift.py` reads the files of the carrier, Swift. `codes.py` lists the events that can happen.
- `importer.py` imports a file into the database, which `store.py` looks after.
- `status.py` answers customers, and lists the parcels that need attention.
