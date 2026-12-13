# playme

playme helps you explore playlist ideas from your local Last.fm listening history. playme is Songzy 2.0; this update focuses on a smoother experience: easier Seed Track selection and clearer input and error messages.

## The same recommendation models

Songzy keeps the three recommendation models and their separate top-10 lists:

- raw co-occurrence
- cosine similarity
- Word2Vec

The focus of playme is the user experience around choosing a Seed Track and handling problems—not replacing or changing these models.

Choose a Seed Track from a Last.fm Data Export CSV to see each model's recommendations.

Listening history stays local. The app does not upload data, create a playlist file, or contact the Last.fm API.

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

Enter both partial artist and track text. Partial matches ignore case and surrounding whitespace; no typo guessing is performed.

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
uv run pytest -q
uv build
```