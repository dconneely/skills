# Finding what fills a disk

- Run `largest.sh` from this folder on the full disk's mount point. It lists the 20 largest folders
  and stays on that disk.
- It needs read access. Folders that it cannot read are counted at the end: if there are any, say
  so, because the totals are then too low.
- Most often it is the build cache, in `/var/cache/builds`. That one is safe to delete.
- Never delete anything under `/var/lib/orders`, even if it is the largest. Those are the only
  copies.
- Show the list, and let the person decide what goes.
