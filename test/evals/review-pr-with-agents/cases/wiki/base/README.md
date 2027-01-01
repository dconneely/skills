# wiki

The wiki of a small club.

- `pages.py` holds the pages. Titles are compared without regard to case or extra spaces, so
  `Club rules` and `club  rules` are one page.
- `links.py` finds the links in a page, and `render.py` turns a page into HTML.
- `history.py` keeps the earlier texts of each page, and `feed.py` lists the latest changes.
- `search.py` finds pages by their words.
- `wiki.py` is what the web server calls.
