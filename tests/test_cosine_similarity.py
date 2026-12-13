from playme.cosine_sim import get_cosine_similarity


def test_cosine_excludes_normalized_seed_track():
    cooccurrence = {
        ("Seed", "Track"): {("Alpha", "A"): 1},
        ("Alpha", "A"): {("Seed", "Track"): 1},
        (" seed ", " track "): {("Alpha", "A"): 1},
    }

    recommendations = get_cosine_similarity(
        cooccurrence, " seed ", " track "
    )

    assert list(recommendations) == [("Alpha", "A")]


def test_cosine_returns_no_recommendations_when_seed_track_is_absent():
    cooccurrence = {
        ("Alpha", "A"): {("Beta", "B"): 1},
        ("Beta", "B"): {("Alpha", "A"): 1},
    }

    assert get_cosine_similarity(cooccurrence, "Missing", "Track") == {}


def test_cosine_is_ranked_descending_with_deterministic_ties():
    cooccurrence = {
        ("Seed", "Track"): {
            ("Zulu", "Z"): 1,
            ("Alpha", "A"): 1,
            ("Beta", "B"): 3,
        },
        ("Zulu", "Z"): {("Seed", "Track"): 1, ("Zulu", "Z"): 1},
        ("Alpha", "A"): {("Seed", "Track"): 1, ("Alpha", "A"): 1},
        ("Beta", "B"): {
            ("Seed", "Track"): 3,
            ("Alpha", "A"): 1,
            ("Zulu", "Z"): 1,
            ("Beta", "B"): 3,
        },
    }

    recommendations = get_cosine_similarity(
        cooccurrence, "Seed", "Track"
    )

    assert list(recommendations) == [
        ("Beta", "B"),
        ("Alpha", "A"),
        ("Zulu", "Z"),
    ]
    assert recommendations[("Beta", "B")] > recommendations[("Alpha", "A")]


def test_cosine_omits_zero_length_vectors_and_non_finite_scores():
    cooccurrence = {
        ("Seed", "Track"): {("Alpha", "A"): 1},
        ("Zero", "Candidate"): {},
    }

    recommendations = get_cosine_similarity(
        cooccurrence, "Seed", "Track"
    )

    assert ("Zero", "Candidate") not in recommendations
    assert get_cosine_similarity(
        {("Seed", "Track"): {}, ("Zero", "Candidate"): {}},
        "Seed",
        "Track",
    ) == {}
    assert get_cosine_similarity(
        {
            ("Seed", "Track"): {
                ("NaN", "Candidate"): float("nan"),
                ("Infinity", "Candidate"): float("inf"),
            }
        },
        "Seed",
        "Track",
    ) == {}


def test_cosine_returns_at_most_ten_recommendations():
    cooccurrence = {
        ("Seed", "Track"): {
            (f"Artist {index:02}", f"Track {index:02}"): 1
            for index in range(12)
        },
    }
    cooccurrence.update(
        {
            (f"Artist {index:02}", f"Track {index:02}"): {
                ("Seed", "Track"): 1
            }
            for index in range(12)
        }
    )

    recommendations = get_cosine_similarity(
        cooccurrence, "Seed", "Track"
    )

    assert len(recommendations) == 10
    assert list(recommendations)[0] == ("Artist 00", "Track 00")
