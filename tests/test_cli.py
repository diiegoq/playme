import pandas as pd

import playme.main as main_module


def write_history(csv_path, rows):
    pd.DataFrame(rows).to_csv(
        csv_path,
        index=False,
        columns=["utc_time", "artist", "track"],
    )


def test_cli_defaults_to_scrobbles_csv_and_prints_seed_scrobble_count(
    tmp_path, monkeypatch
):
    csv_path = tmp_path / "scrobbles.csv"
    write_history(
        csv_path,
        [
            {"utc_time": "06 Dec 2026, 22:52", "artist": "Seed", "track": "Track"},
            {"utc_time": "06 Dec 2026, 22:53", "artist": " seed ", "track": " track "},
            {"utc_time": "06 Dec 2026, 22:54", "artist": "Alpha", "track": "A"},
        ],
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        main_module,
        "get_cooccurrence",
        lambda df, artist, track, csv_path: (
            {("Seed", "Track"): {("Alpha", "A"): 2}},
            {("Alpha", "A"): 2},
        ),
    )
    monkeypatch.setattr(
        main_module,
        "get_cosine_similarity",
        lambda cooccurrence, artist, track: {("Beta", "B"): 0.75},
    )
    monkeypatch.setattr(
        main_module,
        "get_word2vec",
        lambda df, artist, track, csv_path: {},
    )
    answers = iter(["seed", "track"])
    output = []

    exit_code = main_module.run_cli(
        argv=[],
        input_fn=lambda _: next(answers),
        output_fn=output.append,
    )

    assert exit_code == 0
    assert "Seed track: Seed - Track" in output
    assert "Seed track Scrobble count: 2" in output
    assert "=== Co-occurrence ===" in output
    assert "  Alpha - A  (2)" in output
    assert "\n=== Cosine Similarity ===" in output
    assert "  Beta - B  (0.7500)" in output
    assert "\n=== Word2Vec ===" in output
    assert "  No Word2Vec Candidates." in output


def test_cli_accepts_explicit_csv_path(tmp_path, monkeypatch):
    csv_path = tmp_path / "history.csv"
    write_history(
        csv_path,
        [{"utc_time": "06 Dec 2026, 22:52", "artist": "Seed", "track": "Track"}],
    )
    monkeypatch.setattr(
        main_module,
        "get_cooccurrence",
        lambda df, artist, track, csv_path: ({}, {}),
    )
    monkeypatch.setattr(
        main_module,
        "get_cosine_similarity",
        lambda cooccurrence, artist, track: {},
    )
    monkeypatch.setattr(
        main_module,
        "get_word2vec",
        lambda df, artist, track, csv_path: {},
    )
    answers = iter(["seed", "track"])
    output = []

    exit_code = main_module.run_cli(
        argv=[str(csv_path)],
        input_fn=lambda _: next(answers),
        output_fn=output.append,
    )

    assert exit_code == 0
    assert "Seed track Scrobble count: 1" in output
