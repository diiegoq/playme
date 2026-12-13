import argparse
from pathlib import Path

import pandas as pd

try:
    from .cosine_sim import get_cosine_similarity
    from .song2vec import get_word2vec
    from .cooccurrence import get_cooccurrence
except ImportError:
    from cosine_sim import get_cosine_similarity
    from song2vec import get_word2vec
    from cooccurrence import get_cooccurrence

DATA_PATH = Path("scrobbles.csv")
REQUIRED_COLUMNS = {"utc_time", "artist", "track"}


def load_data(csv_path=DATA_PATH):
    csv_path = Path(csv_path)
    if not csv_path.exists():
        raise ValueError(f"Listening history CSV not found: {csv_path}")
    if not csv_path.is_file():
        raise ValueError(f"Listening history CSV is not a file: {csv_path}")

    try:
        df = pd.read_csv(csv_path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, OSError) as error:
        raise ValueError(f"Could not read Listening history CSV '{csv_path}': {error}") from error

    missing = sorted(REQUIRED_COLUMNS - set(df.columns))
    if missing:
        raise ValueError(
            "Listening history CSV is missing required fields: " + ", ".join(missing)
        )

    parsed_times = pd.to_datetime(
        df["utc_time"],
        format="%d %b %Y, %H:%M",
        errors="coerce",
    )
    if parsed_times.isna().any():
        raise ValueError(
            "Listening history CSV contains invalid utc_time values; "
            "expected %d %b %Y, %H:%M"
        )

    df = df.copy()
    df["utc_time"] = parsed_times
    df["artist"] = df["artist"].map(
        lambda value: str(value).strip() if pd.notna(value) else ""
    )
    df["track"] = df["track"].map(
        lambda value: str(value).strip() if pd.notna(value) else ""
    )
    return df

def resolve_song(df, artist, track):
    artist = artist.strip().lower()
    track = track.strip().lower()

    matches = df[
        df['artist'].str.strip().str.lower().str.contains(artist, na=False, regex=False)
        & df['track'].str.strip().str.lower().str.contains(track, na=False, regex=False)
    ]

    if matches.empty: raise ValueError(f"no matches found for '{artist}' - '{track}'")

    print("matches:")
    for artist_name, track_name in matches[['artist', 'track']].drop_duplicates().itertuples(index=False):
        print(f"\t{artist_name} - {track_name}\n")

    return artist_name, track_name


def find_track_matches(df, artist_query, track_query):
    artist_query = str(artist_query).strip().casefold()
    track_query = str(track_query).strip().casefold()

    if not artist_query or not track_query:
        return []

    matches = {}
    for artist, track in df[["artist", "track"]].itertuples(index=False, name=None):
        display_artist = str(artist).strip()
        display_track = str(track).strip()
        normalized_artist = display_artist.casefold()
        normalized_track = display_track.casefold()

        if artist_query in normalized_artist and track_query in normalized_track:
            key = (normalized_artist, normalized_track)
            display = (display_artist, display_track)
            if key not in matches or (display_artist.casefold(), display_track.casefold(), display_artist, display_track) < (
                matches[key][0].casefold(),
                matches[key][1].casefold(),
                matches[key][0],
                matches[key][1],
            ):
                matches[key] = display

    return [matches[key] for key in sorted(matches)]


def resolve_seed_track(df, input_fn=input, output_fn=print):
    while True:
        artist_query = input_fn("Artist: ")
        track_query = input_fn("Track: ")
        if not str(artist_query).strip() or not str(track_query).strip():
            output_fn("Both artist and track text are required.")
            continue

        matches = find_track_matches(df, artist_query, track_query)
        if not matches:
            output_fn("No matching tracks found. Enter different artist and track text.")
            continue

        if len(matches) == 1:
            seed = matches[0]
        else:
            output_fn("Multiple matching tracks:")
            for index, (artist, track) in enumerate(matches, start=1):
                output_fn(f"{index}. {artist} - {track}")

            while True:
                choice = input_fn("Choose a track number: ")
                if not str(choice).strip().isdigit():
                    output_fn("Enter a number from the displayed list.")
                    continue

                choice_index = int(choice)
                if choice_index < 1 or choice_index > len(matches):
                    output_fn("Enter a number from the displayed list.")
                    continue

                seed = matches[choice_index - 1]
                break

        output_fn(f"Seed track: {seed[0]} - {seed[1]}")
        return seed


def count_seed_scrobbles(df, artist, track):
    artist_identity = str(artist).strip().casefold()
    track_identity = str(track).strip().casefold()
    return sum(
        str(scrobble_artist).strip().casefold() == artist_identity
        and str(scrobble_track).strip().casefold() == track_identity
        for scrobble_artist, scrobble_track in df[
            ["artist", "track"]
        ].itertuples(index=False, name=None)
    )


def run_cli(argv=None, input_fn=input, output_fn=print):
    parser = argparse.ArgumentParser(
        prog="playme",
        description="Choose a Seed Track from local Last.fm Listening history.",
    )
    parser.add_argument(
        "csv_path",
        nargs="?",
        default=str(DATA_PATH),
        help="Last.fm CSV path (default: scrobbles.csv)",
    )
    args = parser.parse_args(argv)

    csv_path = Path(args.csv_path)
    try:
        df = load_data(csv_path)
    except ValueError as error:
        output_fn(f"Error: {error}")
        return 1

    artist, track = resolve_seed_track(df, input_fn=input_fn, output_fn=output_fn)
    scrobble_count = count_seed_scrobbles(df, artist, track)
    output_fn(f"Seed track Scrobble count: {scrobble_count}")

    cooccurrence_dict, cooccurrence_results = get_cooccurrence(
        df, artist, track, csv_path
    )
    cosine_similarity_results = get_cosine_similarity(cooccurrence_dict, artist, track)
    word2vec_results = get_word2vec(df, artist, track, csv_path)

    output_fn(f"\nSeed: {artist} - {track}\n")

    output_fn("=== Co-occurrence ===")
    if cooccurrence_results:
        for (candidate_artist, candidate_track), count in list(cooccurrence_results.items())[:10]:
            output_fn(f"  {candidate_artist} - {candidate_track}  ({count})")
    else:
        output_fn("  No co-occurrence Candidates.")

    output_fn("\n=== Cosine Similarity ===")
    if cosine_similarity_results:
        for (candidate_artist, candidate_track), score in list(cosine_similarity_results.items())[:10]:
            output_fn(f"  {candidate_artist} - {candidate_track}  ({score:.4f})")
    else:
        output_fn("  No cosine-similarity Candidates.")

    output_fn("\n=== Word2Vec ===")
    if word2vec_results:
        for (candidate_artist, candidate_track), score in list(word2vec_results.items())[:10]:
            output_fn(f"  {candidate_artist} - {candidate_track}  ({score:.4f})")
    else:
        output_fn("  No Word2Vec Candidates.")

    return 0


def main(argv=None):
    return run_cli(argv=argv)

if __name__ == "__main__":
    raise SystemExit(main())