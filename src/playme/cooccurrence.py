from hashlib import sha256
import pickle
from pathlib import Path

import pandas as pd


WINDOW = pd.Timedelta(minutes=30)
DEFAULT_CACHE_PATH = Path(__file__).parent.parent / "artifacts" / "cooccurrence.pkl"


def _normalize_track(artist, track):
    return str(artist).strip().casefold(), str(track).strip().casefold()


def _display_track(artist, track):
    return str(artist).strip(), str(track).strip()


def _track_order(track):
    return track[0].casefold(), track[1].casefold(), track[0], track[1]


def build_cooccurrence(df):
    events = []
    display_names = {}
    for timestamp, artist, track in df[["utc_time", "artist", "track"]].itertuples(
        index=False, name=None
    ):
        identity = _normalize_track(artist, track)
        display = _display_track(artist, track)
        if identity not in display_names or _track_order(display) < _track_order(
            display_names[identity]
        ):
            display_names[identity] = display
        events.append((timestamp, identity))

    events.sort(key=lambda event: event[0])
    counts = {}
    left = right = 0
    for seed_index, (seed_time, seed_track) in enumerate(events):
        while events[left][0] < seed_time - WINDOW:
            left += 1

        right = max(right, seed_index)
        while right + 1 < len(events) and events[right + 1][0] <= seed_time + WINDOW:
            right += 1

        candidates = {
            events[index][1]
            for index in range(left, right + 1)
            if events[index][1] != seed_track
        }
        for candidate in candidates:
            counts.setdefault(seed_track, {})
            counts[seed_track][candidate] = counts[seed_track].get(candidate, 0) + 1

    return {
        display_names[seed]: {
            display_names[candidate]: counts[seed][candidate]
            for candidate in sorted(counts[seed])
        }
        for seed in sorted(counts)
    }


def get_cooccurrence(df, artist_query, track_query, csv_path, cache_path=None):
    csv_path = Path(csv_path)
    if cache_path is None:
        cache_path = DEFAULT_CACHE_PATH
    else:
        cache_path = Path(cache_path)

    fingerprint = sha256(csv_path.read_bytes()).hexdigest()
    dicc = None
    if cache_path.exists():
        with open(cache_path, "rb") as f:
            cached = pickle.load(f)

        if (
            isinstance(cached, dict)
            and cached.get("version") == 1
            and cached.get("fingerprint") == fingerprint
            and isinstance(cached.get("cooccurrence"), dict)
        ):
            dicc = cached["cooccurrence"]
            print("loading co-occurrence from cache...", end=" ", flush=True)

    if dicc is None:
        print("building co-occurrence matrix...", end=" ", flush=True)
        dicc = build_cooccurrence(df)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(cache_path, "wb") as f:
            pickle.dump(
                {"version": 1, "fingerprint": fingerprint, "cooccurrence": dicc},
                f,
            )

    seed_identity = _normalize_track(artist_query, track_query)
    seed = next(
        (track for track in dicc if _normalize_track(*track) == seed_identity),
        None,
    )
    neighbors = {} if seed is None else dicc[seed]
    aux = dict(
        sorted(
            neighbors.items(),
            key=lambda item: (-item[1], *_track_order(item[0])),
        )
    )

    return dicc, aux