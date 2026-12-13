# playme

playme helps you explore playlist ideas from your local Last.fm listening history. playme is Songzy 2.0; this update focuses on a smoother experience: easier Seed Track selection and clearer input and error messages.

## What is improved

- **Seed Track selection:** enter partial artist and track text, search case-insensitively, and choose from a numbered list when matches are ambiguous.
- **Clearer guidance:** missing fields, unmatched searches, invalid CSV paths, malformed timestamps, and invalid selections now produce explicit feedback.
- **Useful context:** the selected Seed Track is confirmed and its Scrobble count is shown with the recommendations.
- **Three recommendation views:** keep raw co-occurrence, cosine similarity, and Word2Vec rankings in separate top-10 lists.

## The recommendation models

playme keeps the Songzy model set intact:

1. **Co-occurrence** - ranks Candidate Tracks that frequently appear near the Seed Track in the listening neighborhood.
2. **Cosine similarity** - compares Co-occurrence patterns in a dense similarity matrix.
3. **Word2Vec** - learns relationships from listening-history windows and ranks tracks in the resulting vector space.

The models are independent and may produce different top-10 recommendations. 

## Requirements

- Python 3.12+
- `uv`

## Setup

```bash
uv sync
```

## Run

By default, the application uses `scrobbles.csv` in the current project root:

```bash
uv run playme
```

You can also provide a different Last.fm Data Export CSV path:

```bash
uv run playme "C:\path\to\scrobbles.csv"
```

The current direct source-layout entry also exists for development:

```bash
uv run python src\playme\main.py
```

## Choosing a Seed Track

Enter both partial artist and track text. playme normalizes surrounding whitespace and case, but does not guess typos or perform fuzzy matching.

If only one Track matches, it is selected automatically. If several Tracks match, choose one from a numbered list.
The output also shows the Seed Track's total Scrobble count, helping indicate how much evidence is available.

## CSV format

The CSV must contain:

- `utc_time`
- `artist`
- `track`

Timestamps use `%d %b %Y, %H:%M`, for example `06 Dec 2026, 22:52`.

## Recommendation behavior

A Candidate Track is considered for a Seed Track when it was scrobbled within 30 minutes before or after any Scrobble of the Seed Track. A Candidate is counted once per Seed Track Scrobble.

The app prints separate co-occurrence, cosine-similarity, and Word2Vec rankings with at most 10 entries. The Seed Track is excluded.

## Development

```bash
uv build
```