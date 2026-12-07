# Repository guidance

## Build, run, and validation

- Python is 3.12+; use `uv` for the environment and dependencies.
- Install dependencies: `uv sync`
- Run the current legacy CLI directly: `uv run python src\playme\main.py`
- The package entry point declared in `pyproject.toml` is `playme = "playme:main"`; currently `playme.main()` only prints `Hello from playme`, not the recommendation CLI.
- Build distributions: `uv build`
- No test runner, test files, or lint configuration is currently defined. There is therefore no full-suite or single-test command.
- `scrobbles.csv` and `src/artifacts/` are local/generated and ignored by Git; do not commit listening data or model/cache artifacts.

## Architecture

- `src/playme/main.py` is the working CLI implementation. It loads a fixed `scrobbles.csv`, prompts for artist and track text, resolves matches, then invokes all three recommendation implementations.
- `cooccurrence.py` builds or caches an undirected track-neighbor dictionary in `src/artifacts/cooccurrence.pkl`.
- `cosine_sim.py` converts co-occurrence counts into a dense NumPy matrix and ranks cosine similarity for the seed.
- `song2vec.py` builds or loads a Gensim `Word2Vec` model from `src/artifacts/song2vec.model`; listening sessions are 30-minute windows and each track is encoded as `artist|||track`.
- `__init__.py` is the installed-package entry surface, but it currently contains only a placeholder `main()`. Keep package wiring and the script entry point in mind when moving the legacy CLI into package modules.
- `old-code/` is ignored and, where present locally, is historical reference only. The redesigned app in `src/playme/` is the runtime scope.

## Repository conventions

- Read `GLOSSARY.md` before domain changes. Use Listening history, Scrobble, Track, Seed track, Listening neighborhood, Candidate track, and Recommendation rather than the legacy "library", "song", "session", "result", or "similar song" terminology.
- Product behavior takes precedence over legacy implementation:
  - CSV input is intended to be a required file-path argument; expected fields are `utc_time`, `artist`, and `track`, with timestamps formatted as `%d %b %Y, %H:%M`.
  - Track identity is artist plus title, normalized by case and surrounding whitespace; MusicBrainz IDs are ignored.
  - Search is case-insensitive partial text with no typo guessing. Ambiguous matches need numbered choices; no-match searches re-prompt.
  - Candidate evidence comes from the 30 minutes before and after each Seed track Scrobble, counting a Candidate at most once per Seed Scrobble.
  - Recommendation ranking preserves the three legacy methods as separate top-10 lists: raw co-occurrence, cosine similarity, and Word2Vec. Recency weighting is deferred.
  - Recommendations are generated on demand and printed in the CLI, not written to a playlist file.
- Listening history is private and local; do not add upload or telemetry behavior. Later CSV/API source selection must use one active source, not merge sources, and cache/API fallback behavior should be explicit.
- Issue specifications live under ignored `.scratch/<feature>/` using the local markdown conventions in `docs/agents/issue-tracker.md`. The specification is `spec.md`; implementation tickets are numbered `NN-<slug>.md` under `issues/`.
- ADR decisions live under `docs/adr/`; consult them before changing a subsystem they cover.
- The current modules use DataFrames and top-level cache/model files. Preserve that separation unless a change intentionally introduces a loader/repository layer.
