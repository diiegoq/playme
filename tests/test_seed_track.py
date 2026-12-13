import pandas as pd

from playme.main import count_seed_scrobbles, resolve_seed_track


def test_resolves_a_unique_seed_track_automatically():
    history = pd.DataFrame(
        [
            {"artist": "  Radiohead ", "track": "  Karma Police  ", "utc_time": "06 Dec 2026, 22:52"},
            {"artist": "Radiohead", "track": "Karma Police", "utc_time": "06 Dec 2026, 22:53"},
        ]
    )
    answers = iter(["radiohead", "karma"])
    output = []

    seed = resolve_seed_track(history, input_fn=lambda _: next(answers), output_fn=output.append)

    assert seed == ("Radiohead", "Karma Police")
    assert "Seed track: Radiohead - Karma Police" in output


def test_shows_ambiguous_tracks_in_deterministic_order_and_reprompts_for_invalid_choices():
    history = pd.DataFrame(
        [
            {"artist": "Alpha", "track": "Army of Me", "utc_time": "06 Dec 2026, 22:52"},
            {"artist": "Beach House", "track": "Apple Orchard", "utc_time": "06 Dec 2026, 22:53"},
            {"artist": "Beach House", "track": "Apple Orchard", "utc_time": "06 Dec 2026, 22:54"},
        ]
    )
    answers = iter(["a", "a", "nope", "99", "2"])
    output = []

    seed = resolve_seed_track(history, input_fn=lambda _: next(answers), output_fn=output.append)

    assert seed == ("Beach House", "Apple Orchard")
    assert "1. Alpha - Army of Me" in output
    assert "2. Beach House - Apple Orchard" in output
    assert output.index("1. Alpha - Army of Me") < output.index("2. Beach House - Apple Orchard")
    assert output.count("Enter a number from the displayed list.") == 2


def test_no_match_and_blank_searches_reprompt_until_a_track_resolves():
    history = pd.DataFrame(
        [{"artist": "Radiohead", "track": "Karma Police", "utc_time": "06 Dec 2026, 22:52"}]
    )
    answers = iter(["", "radio", "missing", "anything", "radio", "karma"])
    output = []

    seed = resolve_seed_track(history, input_fn=lambda _: next(answers), output_fn=output.append)

    assert seed == ("Radiohead", "Karma Police")
    assert "Both artist and track text are required." in output
    assert "No matching tracks found. Enter different artist and track text." in output


def test_seed_scrobble_count_uses_normalized_artist_and_track_identity():
    history = pd.DataFrame(
        [
            {"artist": "  Radiohead ", "track": "  Karma Police  ", "utc_time": "06 Dec 2026, 22:52"},
            {"artist": "radiohead", "track": "karma police", "utc_time": "06 Dec 2026, 22:53"},
            {"artist": "Radiohead", "track": "Creep", "utc_time": "06 Dec 2026, 22:54"},
        ]
    )

    assert count_seed_scrobbles(history, "RADIOHEAD", "karma POLICE") == 2
