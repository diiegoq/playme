import numpy as np
from numpy.linalg import norm

def get_cosine_similarity(dicc, artist_query, track_query):
    songs = list(dicc.keys())
    song_index = {song: i for i, song in enumerate(songs)}
    n = len(songs)

    matrix = np.zeros((n, n))

    # dicc = {song x: {song y: 5, song z: 2, ...},
    #   song y: {song x: 5, song z: 4, ...}, 
    #   ...
    # }

    for song_a, neighbors in dicc.items():
        for song_b, count in neighbors.items():
            matrix[song_index[song_a]][song_index[song_b]] = count

    seed = (artist_query, track_query)
    seed_vector = matrix[song_index[seed]]

    similarities = {}
    for song, index in song_index.items():
        if song == seed: continue
        vector = matrix[index]
        cosine_sim = np.dot(seed_vector, vector) / (norm(seed_vector) * norm(vector))
        similarities[song] = cosine_sim

    sorted_sim = dict(sorted(similarities.items(), key=lambda x: x[1], reverse=True))
    return sorted_sim