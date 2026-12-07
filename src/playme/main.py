import pandas as pd
from pathlib import Path
from cosine_sim import get_cosine_similarity
from song2vec import get_word2vec, decode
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

def main():

    df = load_data()

    artist_query = input("input artist: ") 
    track_query = input("input song: ")

    try: 
        artist, track = resolve_song(df, artist_query, track_query)
    except ValueError as e:
        print(f"\n{e}")
        return

    co_ocurrence_dict, co_ocurrence_results = get_cooccurrence(df, artist, track)
    cosine_similary_results = get_cosine_similarity(co_ocurrence_dict, artist, track)
    word2vec_results = get_word2vec(df, artist, track)

    print(f"\n\nSeed: {artist} - {track}\n")

    print("=== Co-occurrence ===")
    for (artist, track), count in list(co_ocurrence_results.items())[:10]:
        print(f"  {artist} - {track}  ({count})")

    print("\n=== Cosine Similarity ===")
    for (artist, track), score in list(cosine_similary_results.items())[:10]:
        print(f"  {artist} - {track}  ({score:.4f})")

    print("\n=== Song2Vec ===")
    for key, score in word2vec_results:
        artist, track = decode(key)
        print(f"  {artist} - {track}  ({score:.4f})")

if __name__ == "__main__":
    main()