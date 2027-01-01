# Caching

Let's take a look at how caching works in croft. This is an important topic, and it is worth
spending a moment on it before you go any further.

## Why there is a cache

Caching in croft is not just a speed-up; it is the beating heart of the build. The cache
significantly reduces build time, which makes for a fast, smooth and delightful experience. On the
2,000 notes of the sample collection, a build took 41 seconds without the cache and 6 seconds with
it.

## How long entries live

The cache likes to keep things fresh, so it forgets each entry after 300 seconds. Performing a
modification of this period is done by means of the setting of the `CROFT_CACHE_TTL` environment
variable, which holds a number of seconds.

## Options

- **Skip The Cache:** The `--no-cache` option lets you skip the cache for one build.
- **Rebuild The Cache:** The `--refresh` option lets you rebuild the cache from scratch.

## Things to know

In 0.2.4, a build may have returned stale notes after a note was renamed. This was fixed in 0.2.5.

After moving notes to another folder, you should clear the cache with `croft cache clear`.

For a small collection, the cache might take up more space than the notes themselves.

At the end of the day, caching is all about speed. That is the real win.
