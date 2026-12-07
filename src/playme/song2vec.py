from pathlib import Path
from gensim.models import Word2Vec
import pandas as pd

def encode(artist, track): return f"{artist}|||{track}"
def decode(s): a, t = s.split("|||", 1); return a, t

def build_word2vec(df):
    sessions, current = [], []
    for _, row in df.iterrows():
        song = encode(row['artist'], row['track'])
        if current and (current[-1][1] - row['utc_time']) > pd.Timedelta(minutes=30):
            sessions.append([s for s, _ in current])
            current = []
        current.append((song, row['utc_time']))
    if current:
        sessions.append([s for s, _ in current])

    model = Word2Vec(sentences=sessions, vector_size=100, window=10, min_count=5, workers=4, sg=1)
    return model

def get_word2vec(df, artist_query, track_query):
    model_path = Path(__file__).parent.parent / "artifacts" / "song2vec.model"

    if model_path.exists(): 
        print("loading model from cache...", end=" ", flush=True)
        model = Word2Vec.load(str(model_path))
    else:
        print("training model...", end=" ", flush=True)
        model = build_word2vec(df)
        model_path.parent.mkdir(exist_ok=True)
        model.save(str(model_path))
        
    seed = encode(artist_query, track_query)
    similar = model.wv.most_similar(seed, topn=10)

    return similar