# Retry change, for the docs

This took us a while. We started with the doubling waits, and in March somebody noticed labels going
missing at the Saturday market. We first thought it was the cable. Then we tried 8 retries, which
made it worse. It turned out that the printer's own queue holds 4 jobs, and it silently drops
anything above that, so more retries meant more lost labels.

What we ended up with, out in 3.0:

- 3 retries, 2 seconds apart, no doubling.
- The setting is now `retries`, 0 to 4. More than 4 is refused at start-up, because of the printer's
  queue.
- New setting `retry_wait`, seconds between tries, default 2.
- `retry_max` still works until 4.0, with a warning in the log.
