# Repository guidance

## Project shape

- The root project is a Python 3.12+ package using the `src/` layout. The package is `src/untitled_playlist_app/`; its `main()` function is exposed by the `untitled-playlist-app` console command in `pyproject.toml`.
- Dependencies and build configuration belong in the root `pyproject.toml`; use `uv` to manage the environment.
- The root app is currently a minimal scaffold. `old-code/` is the ignored legacy application and a reference for product behavior, not part of the root package or its runtime.

## Product direction

- The first version is a personal, local CLI. It reads a Last.fm Data Export CSV supplied as a required file-path argument; expected fields are `utc_time`, `artist`, and `track`, with timestamps in `%d %b %Y, %H:%M` format.
- On each run, prompt for an artist and/or track search. Match case-insensitive partial text without typo guessing; show choices when ambiguous and re-prompt when there are no matches.
- Identify tracks by artist and title, ignoring case and surrounding whitespace. Ignore MusicBrainz IDs.
- Recommendations are for playlist-making: candidates are other tracks found in the user's history. A candidate is in a seed track's listening neighborhood if it was scrobbled within 30 minutes before or after a seed scrobble. Count each candidate at most once per seed scrobble.
- Rank the top 10 candidates, giving more weight to recent neighborhoods with a 90-day half-life; older evidence continues to count. Generate recommendations on demand and display a ranked list in the CLI, not a playlist file.
- Keep listening history local. Do not upload it or add telemetry.
- Later, Last.fm API retrieval should sync automatically when the CLI runs, initially fetch all available history, then cache locally and update incrementally. Use either API or CSV as the active source, not a merge. If API sync fails, use cached API history with a clear warning; if no cache exists, ask for a CSV path.
- The legacy app in `old-code/` uses co-occurrence counts, cosine similarity, and Word2Vec. These are historical context, not requirements for the redesigned app.

## Commands

- Install/sync dependencies: `uv sync`
- Run the app: `uv run untitled-playlist-app`
- Build the package: `uv build`
- No test suite, test runner, or lint configuration is currently defined, so there is no existing full-suite or single-test command.
