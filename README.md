# Glen's Favorite Books

My favorite books from each year, published with GitHub Pages at https://gdr1018.github.io/glenreading/

## Adding a book

Open `index.html`, find the book list near the bottom (the block marked `HOW TO EDIT`), and add a line under the right year:

```json
{"title": "Book Title", "author": "Author Name", "genres": ["Fiction"], "isbn": "9780000000000"},
```

Commit the change. A GitHub Action (`.github/workflows/publish.yml`) then downloads the cover from Open Library into `images/ISBN.jpg` and commits it. GitHub Pages publishes from the `main` branch, so the site updates within a minute or two.

- The ISBN links the book to its Bookshop.org page through affiliate ID 127010 (`https://bookshop.org/a/127010/ISBN`). The ID is set once near the bottom of `index.html` as `BOOKSHOP_AFFILIATE_ID`.
- Use the ISBN of the US edition you want people to buy. The cover comes from that same ISBN.
- If Open Library has no cover, or the wrong one, for that ISBN:
  - `"cover": "978..."` takes the cover from another edition.
  - `"cover": "https://..."` uses a specific image.
  - `"cover": "none"` skips the download, and the page shows a colored title card.
  - You can also drop your own image into `images/` named `ISBN.jpg`. The Action never overwrites an existing file.
- `"genres"` puts the book under those genre links at the top of the page. A book can have more than one. Each genre also gets its own shareable link, like `/glenreading/#fiction`. Spell genres consistently, or a near-duplicate like "Memoirs" becomes its own link. Current genres: Memoir & Biography, Fiction, History, Business & Tech, Ideas & Self-Help, Politics & Society, True Crime.
- Books without an ISBN link to a Bookshop.org search instead.
- Add `"link": "https://..."` to point a book somewhere else.

## Running the cover script locally

```
python3 scripts/fetch_covers.py
```

It only needs Python 3 and fetches just the covers that are missing.
