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

    songs = set(dicc)
    for neighbors in dicc.values():
        songs.update(neighbors)
    songs = sorted(songs, key=_track_order)

    song_index = {song: i for i, song in enumerate(songs)}
    n = len(songs)

    matrix = np.zeros((n, n))

    for song_a, neighbors in dicc.items():
        for song_b, count in neighbors.items():
            forward = song_index[song_a]
            reverse = song_index[song_b]
            symmetric_count = max(
                matrix[forward][reverse],
                matrix[reverse][forward],
                count,
            )
            matrix[forward][reverse] = symmetric_count
            matrix[reverse][forward] = symmetric_count

    seed_vector = matrix[song_index[seed]]
    seed_norm = norm(seed_vector)
    if seed_norm == 0:
        return {}

    similarities = {}
    for song, index in song_index.items():
        if song == seed:
            continue
        vector = matrix[index]
        vector_norm = norm(vector)
        if vector_norm == 0:
            continue

        cosine_sim = np.dot(seed_vector, vector) / (seed_norm * vector_norm)
        if np.isfinite(cosine_sim):
            similarities[song] = float(cosine_sim)

    return dict(
        sorted(
            similarities.items(),
            key=lambda item: (-item[1], _track_order(item[0]))
        )[:10]
    )