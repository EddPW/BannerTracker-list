# Banner Tracker list

The banner list that the Banner Tracker app downloads by itself. A new `banners.json` on `main` reaches every copy of the app
the next time it opens, or within about 6 hours if it stays open.

Dates come from public news and fan sites and can be wrong. Character art is only linked, not stored here, and belongs to the game companies.

## Rules for `banners.json`

- `updated`: today's date. The app ignores a list with an older date than the one it has.
- `banners`: characters only, no weapon banners. One entry per group of characters with the same start and end.
  - `id`: never change it while the banner is running or coming up. Wishlists depend on it.
  - `game`: exactly as in `games`.
  - `start` / `end`: `2027-01-05T17:59` is server time, `2027-01-05T17:59Z` is UTC. Version starts are usually UTC (same moment
    everywhere); phase changes are usually server time.
  - `startDayOnly` / `endDayOnly`: `true` when only the day is known.
  - `note`: short, for example when sources disagree or there is only one source.
  - Remove banners 30 days after they end.
- `art`: a direct https link per character. `x` / `y` are the position of the face and `view` how much of the picture's height a
  card shows (0 to 1). Leave it out if there is no good picture; the app then shows a coloured card.
- `games`: `cost` per pull, `pity` for a guaranteed top-rarity character.

## Before publishing

```bash
git show HEAD:banners.json > /tmp/old.json && python3 check.py --art --old /tmp/old.json
```

Only publish when it says OK.
