# feedsync

Copies every entry of a feed into a local store. `sync(Client(send), Store())` reads the feed page
by page. `send` takes a cursor and returns a status and a page.

## When something fails

- A page that fails with a 5xx status is tried again, up to 3 times, with a longer wait each time.
  Any other status stops the sync at once. `Client(send, retries=N)` changes the number of retries,
  and 0 turns them off.
- A sync that was interrupted carries on where it stopped when it is run again with the same store.
  After a complete sync the next one starts from the first page, so that it picks up edits.
