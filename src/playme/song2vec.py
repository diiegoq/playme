from hashlib import sha256
import json
from math import isfinite
from pathlib import Path

from gensim.models import Word2Vec
import pandas as pd


WINDOW = pd.Timedelta(minutes=30)
DEFAULT_CACHE_PATH = Path(__file__).parent.parent / "artifacts" / "song2vec.model"


def _normalize_track(artist, track):
    return str(artist).strip().casefold(), str(track).strip().casefold()


def encode(artist, track):
    artist, track = _normalize_track(artist, track)
    return f"{artist}|||{track}"


def decode(value):
    artist, track = value.split("|||", 1)
    return artist, track


def build_word2vec(df):
    listening_windows = []
    current = []
    previous_time = None

    events = sorted(
        df[["utc_time", "artist", "track"]].itertuples(index=False, name=None),
        key=lambda event: event[0],
    )
    for timestamp, artist, track in events:
        if previous_time is not None and timestamp - previous_time > WINDOW:
            listening_windows.append(current)
            current = []
        current.append(encode(artist, track))
        previous_time = timestamp

    if current:
        listening_windows.append(current)

    return Word2Vec(
        sentences=listening_windows,
        vector_size=100,
        window=10,
        min_count=5,
        workers=4,
        sg=1,
    )


def _display_names(df):
    display_names = {}
    for artist, track in df[["artist", "track"]].itertuples(index=False, name=None):
        identity = _normalize_track(artist, track)
        display = (str(artist).strip(), str(track).strip())
        if identity not in display_names or (
            display[0].casefold(),
            display[1].casefold(),
            display[0],
            display[1],
        ) < (
            display_names[identity][0].casefold(),
            display_names[identity][1].casefold(),
            display_names[identity][0],
            display_names[identity][1],
        ):
            display_names[identity] = display
    return display_names


def _rank_word2vec(model, df, artist_query, track_query):
    seed = encode(artist_query, track_query)
    if seed not in model.wv:
        return {}

    try:
        vocabulary = getattr(model.wv, "index_to_key", [])
        candidate_count = max(len(vocabulary), 10)
        similar = model.wv.most_similar(seed, topn=candidate_count)
    except (KeyError, AttributeError, TypeError):
        return {}

    display_names = _display_names(df)
    seed_identity = _normalize_track(artist_query, track_query)
    ranked = {}
    for candidate, score in similar:
        identity = _normalize_track(*decode(candidate))
        if identity == seed_identity:
            continue
        try:
            numeric_score = float(score)
        except (TypeError, ValueError):
            continue
        if not isfinite(numeric_score):
            continue
        display = display_names.get(identity, (identity[0], identity[1]))
        ranked[identity] = (numeric_score, display)

    ordered = sorted(
        ranked.values(),
        key=lambda item: (-item[0], item[1][0].casefold(), item[1][1].casefold()),
    )
    return {display: score for score, display in ordered[:10]}


def _csv_fingerprint(csv_path):
    return sha256(Path(csv_path).read_bytes()).hexdigest()


def _history_fingerprint(df):
    canonical = df[["utc_time", "artist", "track"]].copy()
    canonical["utc_time"] = canonical["utc_time"].map(str)
    canonical["artist"] = canonical["artist"].map(lambda value: str(value).strip().casefold())
    canonical["track"] = canonical["track"].map(lambda value: str(value).strip().casefold())
    payload = canonical.to_csv(index=False).encode("utf-8")
    return sha256(payload).hexdigest()


def _fingerprint_path(model_path):
    return model_path.with_name(model_path.name + ".fingerprint.json")


def get_word2vec(df, artist_query, track_query, csv_path=None, cache_path=None):
    model_path = DEFAULT_CACHE_PATH if cache_path is None else Path(cache_path)
    if csv_path is None:
        fingerprint = _history_fingerprint(df)
    else:
        csv_path = Path(csv_path)
        fingerprint = _csv_fingerprint(csv_path)

    fingerprint_path = _fingerprint_path(model_path)
    cache_is_valid = False
    if model_path.exists() and fingerprint_path.exists():
        try:
            metadata = json.loads(fingerprint_path.read_text(encoding="utf-8"))
            cache_is_valid = (
                metadata.get("version") == 1
                and metadata.get("fingerprint") == fingerprint
            )
        except (json.JSONDecodeError, OSError):
            cache_is_valid = False

    if cache_is_valid:
        print("loading Word2Vec model from cache...", end=" ", flush=True)
        model = Word2Vec.load(str(model_path))
    else:
        print("training Word2Vec model...", end=" ", flush=True)
        model = build_word2vec(df)
        model_path.parent.mkdir(parents=True, exist_ok=True)
        model.save(str(model_path))
        fingerprint_path.write_text(
            json.dumps({"version": 1, "fingerprint": fingerprint}),
            encoding="utf-8",
        )

    ranked = _rank_word2vec(model, df, artist_query, track_query)
    print()
    return ranked