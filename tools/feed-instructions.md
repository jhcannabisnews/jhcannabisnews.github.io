# RSS feed (feed.xml)

`feed.xml` is an RSS 2.0 feed of the blog articles listed on `blog.html`. It is built by `tools/build_feed.py`.

## One-time: advertise the feed

Add this line inside `<head>` of every page, next to the `<link rel="icon" ...>` line:

```html
<link rel="alternate" type="application/rss+xml" title="J&amp;H Cannabis News Blog" href="https://jhcannabisnews.com/feed.xml">
```

At minimum put it on `index.html`, `blog.html` and every blog article.

## Every release

Add one step to `tools/RELEASE_STEPS.md`, after the blog card and sitemap steps (section 2) and before the commit:

```
py -3 tools/build_feed.py
```

- Run it from the repo root after `blog.html` has the new card.
- Stage `feed.xml` with the rest: `git add -- ... feed.xml`.
- The script only includes cards whose `data-show-after` time has already passed (UTC now), so a scheduled article stays out of the feed until its release time. Re-run it (and push) after the release time if the article was scheduled ahead, or the feed will lag until the next release.
- The description is each article's own `<meta name="description">`; the card text is only a fallback.
- Cards with no `data-show-after` (the October articles) are always included, dated from the card's date label.
- Check: `py -3 -c "import xml.etree.ElementTree as E; E.parse('feed.xml')"` should print nothing.
