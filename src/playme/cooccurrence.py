from pathlib import Path
import pickle
import pandas as pd

def build_cooccurrence(df):
    left = right = 0
    dicc= {}

    while right < len(df):
        # window
        while df.iloc[left]['utc_time'] - df.iloc[right]['utc_time'] > pd.Timedelta(minutes=30):
            left += 1

        for i in range(left, right):
            l, r = df.iloc[i], df.iloc[right]    
            pair_left = (l['artist'], l['track'])
            pair_right = (r['artist'], r['track'])
            
            if pair_left == pair_right: continue

            if pair_left not in dicc: dicc[pair_left] = {}
            if pair_right not in dicc: dicc[pair_right] = {}

            dicc[pair_left][pair_right] = dicc[pair_left].get(pair_right, 0) + 1
            dicc[pair_right][pair_left] = dicc[pair_right].get(pair_left, 0) + 1

            # print(f"L: {l['utc_time']} {l['artist']} - {l['track']}")
            # print(f"R: {r['utc_time']} {r['artist']} - {r['track']}")
            # print("--")
        right += 1

    return dicc

def get_cooccurrence(df, artist_query, track_query):
    cache_path = Path(__file__).parent.parent / "artifacts" / "cooccurrence.pkl"
    if cache_path.exists():
        print("loading co-occurrence from cache...", end=" ", flush=True)
        with open(cache_path, "rb") as f:
            dicc = pickle.load(f)
    else:
        print("building co-occurrence matrix...", end=" ", flush=True)
        dicc = build_cooccurrence(df)
        cache_path.parent.mkdir(exist_ok=True)
        with open(cache_path, "wb") as f:
            pickle.dump(dicc, f)

    aux = dicc[(artist_query, track_query)]
    aux = dict(sorted(aux.items(), key=lambda item: item[1], reverse=True))

    return dicc, aux