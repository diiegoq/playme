import pandas as pd
from pathlib import Path

try:
    from .cosine_sim import get_cosine_similarity
    from .song2vec import get_word2vec
    from .cooccurrence import get_cooccurrence
except ImportError:
    from cosine_sim import get_cosine_similarity
    from song2vec import get_word2vec
    from cooccurrence import get_cooccurrence

DATA_PATH = "scrobbles.csv"

def load_data():
    df = pd.read_csv(DATA_PATH)

    df = df.drop(columns=['uts'])
    df['utc_time'] = pd.to_datetime(df['utc_time'], format='%d %b %Y, %H:%M')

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

def main():

    df = load_data()
    artist, track = resolve_seed_track(df)

    co_ocurrence_dict, co_ocurrence_results = get_cooccurrence(
        df, artist, track, DATA_PATH
    )
    cosine_similary_results = get_cosine_similarity(co_ocurrence_dict, artist, track)
    word2vec_results = get_word2vec(df, artist, track, DATA_PATH)

    print(f"\n\nSeed: {artist} - {track}\n")

    print("=== Co-occurrence ===")
    for (artist, track), count in list(co_ocurrence_results.items())[:10]:
        print(f"  {artist} - {track}  ({count})")

    print("\n=== Cosine Similarity ===")
    if cosine_similary_results:
        for (artist, track), score in list(cosine_similary_results.items())[:10]:
            print(f"  {artist} - {track}  ({score:.4f})")
    else:
        print("  No cosine-similarity Candidates.")

    print("\n=== Word2Vec ===")
    if word2vec_results:
        for (artist, track), score in word2vec_results.items():
            print(f"  {artist} - {track}  ({score:.4f})")
    else:
        print("  No Word2Vec Candidates.")

if __name__ == "__main__":
    main()