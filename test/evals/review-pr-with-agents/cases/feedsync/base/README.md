# feedsync

Copies every entry of a feed into a local store. `sync(Client(send), Store())` reads the feed page
by page. `send` takes a cursor and returns a status and a page.
