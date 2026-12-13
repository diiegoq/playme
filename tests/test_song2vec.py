import json

import pandas as pd

import playme.song2vec as song2vec


class FakeKeyedVectors:
    def __init__(self, similarities=None, vocabulary=None):
        self.similarities = similarities or {}
        self.index_to_key = vocabulary or list(self.similarities)

    def __contains__(self, key):
        return key in self.index_to_key

    def most_similar(self, seed, topn=10):
        return self.similarities.get(seed, [])[:topn]


class FakeModel:
    def __init__(self, keyed_vectors):
        self.wv = keyed_vectors


def test_build_listening_windows_are_sorted_and_normalized(monkeypatch):
    captured = {}

    def fake_word2vec(*, sentences, vector_size, window, min_count, workers, sg):
        captured["sentences"] = sentences
        captured["settings"] = {
            "vector_size": vector_size,
            "window": window,
            "min_count": min_count,
            "workers": workers,
            "sg": sg,
        }
        return object()

    monkeypatch.setattr(song2vec, "Word2Vec", fake_word2vec)
    history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:46"), "artist": "Beta", "track": "B"},
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": " Alpha ", "track": " A "},
            {"utc_time": pd.Timestamp("2026-12-06 10:15"), "artist": "Beta", "track": "B"},
        ]
    )

    song2vec.build_word2vec(history)

    assert captured["sentences"] == [
        ["alpha|||a", "beta|||b"],
        ["beta|||b"],
    ]
    assert captured["settings"] == {
        "vector_size": 100,
        "window": 10,
        "min_count": 5,
        "workers": 4,
        "sg": 1,
    }


def test_word2vec_excludes_seed_limits_ties_and_normalizes_candidates(tmp_path):
    csv_path = tmp_path / "scrobbles.csv"
    cache_path = tmp_path / "song2vec.model"
    csv_path.write_text("utc_time,artist,track\n", encoding="utf-8")
    history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": " Alpha ", "track": " A "},
            {"utc_time": pd.Timestamp("2026-12-06 10:01"), "artist": "Seed", "track": "Track"},
        ]
    )
    fake_model = FakeModel(
        FakeKeyedVectors(
            similarities={
                "seed|||track": [
                    ("seed|||track", 1.0),
                    ("zulu|||z", 0.5),
                    ("alpha|||a", 0.5),
                ]
            },
            vocabulary=["seed|||track", "zulu|||z", "alpha|||a"],
        )
    )

    recommendations = song2vec._rank_word2vec(
        fake_model,
        history,
        " seed ",
        " track ",
    )

    assert list(recommendations) == [
        ("Alpha", "A"),
        ("zulu", "z"),
    ]


def test_word2vec_returns_no_recommendations_when_seed_is_unavailable(tmp_path):
    csv_path = tmp_path / "scrobbles.csv"
    csv_path.write_text("utc_time,artist,track\n", encoding="utf-8")
    history = pd.DataFrame(
        [{"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Alpha", "track": "A"}]
    )
    fake_model = FakeModel(FakeKeyedVectors(vocabulary=["alpha|||a"]))

    recommendations = song2vec._rank_word2vec(fake_model, history, "Missing", "Track")

    assert recommendations == {}


def test_word2vec_ranking_returns_at_most_ten_candidates():
    similarities = {
        "seed|||track": [
            (f"artist {index:02}|||track {index:02}", 1.0)
            for index in range(12)
        ]
    }
    fake_model = FakeModel(
        FakeKeyedVectors(
            similarities=similarities,
            vocabulary=["seed|||track"] + [candidate for candidate, _ in similarities["seed|||track"]],
        )
    )
    history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Seed", "track": "Track"},
        ]
    )

    recommendations = song2vec._rank_word2vec(fake_model, history, "Seed", "Track")

    assert len(recommendations) == 10
    assert list(recommendations)[0] == ("artist 00", "track 00")


def test_word2vec_cache_reuse_requires_matching_csv_fingerprint(tmp_path, monkeypatch, capsys):
    csv_path = tmp_path / "scrobbles.csv"
    cache_path = tmp_path / "song2vec.model"
    csv_path.write_text("first", encoding="utf-8")
    history = pd.DataFrame(
        [{"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Seed", "track": "Track"}]
    )
    built = []
    loaded = []

    def fake_build(df):
        built.append(df)
        model = FakeModel(
            FakeKeyedVectors(
                similarities={"seed|||track": [("seed|||track", 1.0)]},
                vocabulary=["seed|||track"],
            )
        )
        model.save = lambda path: cache_path.write_bytes(b"model")
        return model

    def fake_load(path):
        loaded.append(path)
        return FakeModel(
            FakeKeyedVectors(
                similarities={"seed|||track": [("seed|||track", 1.0)]},
                vocabulary=["seed|||track"],
            )
        )

    monkeypatch.setattr(song2vec, "build_word2vec", fake_build)
    monkeypatch.setattr(song2vec.Word2Vec, "load", fake_load)

    assert song2vec.get_word2vec(history, "Seed", "Track", csv_path, cache_path) == {}
    assert len(built) == 1
    assert "training Word2Vec model" in capsys.readouterr().out

    assert song2vec.get_word2vec(history, "Seed", "Track", csv_path, cache_path) == {}
    assert len(loaded) == 1
    assert "loading Word2Vec model from cache" in capsys.readouterr().out

    csv_path.write_text("changed", encoding="utf-8")
    assert song2vec.get_word2vec(history, "Seed", "Track", csv_path, cache_path) == {}
    assert len(built) == 2
