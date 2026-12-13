import numpy as np
from numpy.linalg import norm


def _normalize_track(artist, track):
    return str(artist).strip().casefold(), str(track).strip().casefold()


def _track_order(track):
    return track[0].casefold(), track[1].casefold(), track[0], track[1]


def get_cosine_similarity(dicc, artist_query, track_query):
    seed_identity = _normalize_track(artist_query, track_query)
    seed = next(
        (
            track
            for track in dicc
            if _normalize_track(*track) == seed_identity
        ),
        None,
    )
    if seed is None:
        return {}

    tracks = set(dicc)
    for neighbors in dicc.values():
        tracks.update(neighbors)
    tracks = sorted(tracks, key=_track_order)

    track_index = {track: i for i, track in enumerate(tracks)}
    n = len(tracks)

    matrix = np.zeros((n, n))

    for track_a, neighbors in dicc.items():
        for track_b, count in neighbors.items():
            forward = track_index[track_a]
            reverse = track_index[track_b]
            symmetric_count = max(
                matrix[forward][reverse],
                matrix[reverse][forward],
                count,
            )
            matrix[forward][reverse] = symmetric_count
            matrix[reverse][forward] = symmetric_count

    seed_vector = matrix[track_index[seed]]
    seed_norm = norm(seed_vector)
    if seed_norm == 0 or not np.isfinite(seed_norm):
        return {}

    similarities = {}
    for track, index in track_index.items():
        if _normalize_track(*track) == seed_identity:
            continue
        vector = matrix[index]
        vector_norm = norm(vector)
        if vector_norm == 0 or not np.isfinite(vector_norm):
            continue

        cosine_sim = np.dot(seed_vector, vector) / (seed_norm * vector_norm)
        if np.isfinite(cosine_sim):
            similarities[track] = float(cosine_sim)

    return dict(
        sorted(
            similarities.items(),
            key=lambda item: (-item[1], _track_order(item[0]))
        )[:10]
    )