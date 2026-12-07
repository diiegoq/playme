# playme

playme creates playlist-making recommendations from your local Last.fm listening history.

Choose a Seed Track from a Last.fm Data Export CSV, then see three top-10 rankings:

- raw co-occurrence
- cosine similarity
- Word2Vec

Listening history stays local. The app does not upload data, create a playlist file, or contact the Last.fm API.

## Requirements

- Python 3.12+
- `uv`

## Setup

```bash
uv sync
```

## Run

The application requires the path to a Last.fm Data Export CSV:

```bash
uv run playme "C:\path\to\scrobbles.csv"
```

The current direct source-layout entry also exists for development:

```bash
uv run python src\playme\main.py
```

Enter both partial artist and track text. Partial matches ignore case and surrounding whitespace; no typo guessing is performed.

If only one Track matches, it is selected automatically. If several Tracks match, choose one from a numbered list.

## CSV format

The CSV must contain:

- `utc_time`
- `artist`
- `track`

Timestamps use `%d %b %Y, %H:%M`, for example `06 Dec 2026, 22:52`.

## Recommendation behavior

A Candidate Track is considered for a Seed Track when it was scrobbled within 30 minutes before or after any Scrobble of the Seed Track. A Candidate is counted once per Seed Track Scrobble.

The app prints separate co-occurrence, cosine-similarity, and Word2Vec rankings with at most 10 entries. The Seed Track is excluded. Equal scores are ordered by artist name, then track title.

## Build

```bash
uv build
```