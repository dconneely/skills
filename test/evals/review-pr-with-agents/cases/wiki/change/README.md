# wiki

The wiki of a small club.

- `pages.py` holds the pages. Titles are compared without regard to case or extra spaces, so
  `Club rules` and `club  rules` are one page.
- `access.py` says who may read a page.
- `links.py` finds the links in a page, and `render.py` turns a page into HTML.
- `history.py` keeps the earlier texts of each page, and `feed.py` lists the latest changes.
- `search.py` finds pages by their words.
- `wiki.py` is what the web server calls.

A private page is for members only. To anyone else it looks as if there were no such page.

Renaming a page keeps everything that belongs to it, and the links to it in other pages go on
working. `{{Title}}` in a page shows the text of another page. A page that is missing, that the
reader may not see or that would include itself shows nothing.
