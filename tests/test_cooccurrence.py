import pandas as pd

from playme.cooccurrence import build_cooccurrence, get_cooccurrence


def test_counts_each_candidate_once_per_seed_scrobble_in_both_time_directions():
    history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:02"), "artist": " beta ", "track": " b "},
            {"utc_time": pd.Timestamp("2026-12-06 10:30"), "artist": "After", "track": "Boundary"},
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Alpha", "track": "A"},
            {"utc_time": pd.Timestamp("2026-12-06 09:30"), "artist": "Before", "track": "Boundary"},
            {"utc_time": pd.Timestamp("2026-12-06 10:01"), "artist": "Beta", "track": "B"},
        ]
    )

    recommendations = build_cooccurrence(history)

    assert recommendations[("Alpha", "A")][("Beta", "B")] == 1
    assert recommendations[("Beta", "B")][("Alpha", "A")] == 2
    assert recommendations[("Alpha", "A")][("Before", "Boundary")] == 1
    assert recommendations[("Alpha", "A")][("After", "Boundary")] == 1


def test_repeated_seed_scrobbles_contribute_independent_evidence_and_seed_is_excluded():
    history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Alpha", "track": "A"},
            {"utc_time": pd.Timestamp("2026-12-06 10:05"), "artist": "Beta", "track": "B"},
            {"utc_time": pd.Timestamp("2026-12-06 11:00"), "artist": " alpha ", "track": " a "},
            {"utc_time": pd.Timestamp("2026-12-06 11:05"), "artist": "Beta", "track": "B"},
        ]
    )

    recommendations = build_cooccurrence(history)

    assert recommendations[("Alpha", "A")][("Beta", "B")] == 2
    assert all(
        seed != candidate
        for seed, candidates in recommendations.items()
        for candidate in candidates
    )


def test_normalized_seed_identity_is_excluded_and_out_of_window_tracks_are_ignored():
    history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Alpha", "track": "A"},
            {"utc_time": pd.Timestamp("2026-12-06 10:05"), "artist": " alpha ", "track": " a "},
            {"utc_time": pd.Timestamp("2026-12-06 10:36"), "artist": "Beta", "track": "B"},
        ]
    )

    assert build_cooccurrence(history) == {}


def test_get_cooccurrence_orders_ties_and_rebuilds_when_csv_changes(tmp_path, capsys):
    csv_path = tmp_path / "scrobbles.csv"
    cache_path = tmp_path / "cooccurrence.pkl"
    first_history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Seed", "track": "Track"},
            {"utc_time": pd.Timestamp("2026-12-06 10:01"), "artist": "Zulu", "track": "Z"},
            {"utc_time": pd.Timestamp("2026-12-06 10:02"), "artist": "Alpha", "track": "A"},
        ]
    )
    first_history.to_csv(csv_path, index=False)

    _, first_ranking = get_cooccurrence(
        first_history, " seed ", "TRACK", csv_path, cache_path
    )

    assert list(first_ranking) == [("Alpha", "A"), ("Zulu", "Z")]
    capsys.readouterr()

    _, cached_ranking = get_cooccurrence(
        first_history, "Seed", "Track", csv_path, cache_path
    )
    assert cached_ranking == first_ranking
    assert "loading co-occurrence from cache" in capsys.readouterr().out

    second_history = pd.DataFrame(
        [
            {"utc_time": pd.Timestamp("2026-12-06 10:00"), "artist": "Seed", "track": "Track"},
            {"utc_time": pd.Timestamp("2026-12-06 10:01"), "artist": "Beta", "track": "B"},
        ]
    )
    second_history.to_csv(csv_path, index=False)

    _, second_ranking = get_cooccurrence(
        second_history, "Seed", "Track", csv_path, cache_path
    )

    assert list(second_ranking) == [("Beta", "B")]
