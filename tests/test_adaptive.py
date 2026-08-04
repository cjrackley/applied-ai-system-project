"""Ground-truth tests for adaptive.adjust_preferences.

Written from docs/build_spec.md, not from the implementation's behavior.
This file is FROZEN once written: never edit, weaken, skip, or delete a
test to make an implementation pass.
"""

import pytest

from adaptive import adjust_preferences
from src.recommender import recommend_songs


def make_song(**overrides):
    """Build a full song dict; override any attribute per test."""
    song = {
        "id": 1,
        "title": "Test Song",
        "artist": "Test Artist",
        "genre": "pop",
        "mood": "happy",
        "energy": 0.5,
        "tempo_bpm": 120.0,
        "valence": 0.5,
        "danceability": 0.5,
        "acousticness": 0.5,
    }
    song.update(overrides)
    return song


def make_prefs(**overrides):
    prefs = {
        "genre": "pop",
        "mood": "happy",
        "energy": 0.5,
        "valence": 0.5,
        "tempo_bpm": 120.0,
        "acousticness": 0.5,
    }
    prefs.update(overrides)
    return prefs


TEMPO_RANGE = (90.0, 150.0)


def test_upper_bound_band_clamp_on_unit_attribute():
    # Anchor 0.5 -> band [0.25, 0.75]; liked average 0.95 clamps to 0.75.
    prefs = make_prefs(energy=0.5)
    liked = [make_song(id=1, energy=0.95)]
    result = adjust_preferences(prefs, liked, TEMPO_RANGE)
    assert result["energy"] == pytest.approx(0.75)


def test_lower_bound_band_clamp_on_unit_attribute():
    # Anchor 0.5 -> band [0.25, 0.75]; liked average 0.05 clamps to 0.25.
    prefs = make_prefs(valence=0.5)
    liked = [make_song(id=1, valence=0.05)]
    result = adjust_preferences(prefs, liked, TEMPO_RANGE)
    assert result["valence"] == pytest.approx(0.25)


def test_tempo_band_uses_catalog_range():
    # Catalog range (90, 150) -> width 60 -> band offset 15.
    # Anchor 120 -> band [105, 135].
    prefs = make_prefs(tempo_bpm=120.0)
    liked_fast = [make_song(id=1, tempo_bpm=150.0)]
    liked_slow = [make_song(id=2, tempo_bpm=90.0)]
    assert adjust_preferences(prefs, liked_fast, TEMPO_RANGE)[
        "tempo_bpm"
    ] == pytest.approx(135.0)
    assert adjust_preferences(prefs, liked_slow, TEMPO_RANGE)[
        "tempo_bpm"
    ] == pytest.approx(105.0)


def test_validation_clamp_to_valid_range_upper():
    # Anchor 0.9 -> raw band [0.65, 1.15]; effective band [0.65, 1.0].
    # Liked average 1.0 -> result 1.0, never above the valid range.
    prefs = make_prefs(energy=0.9)
    liked = [make_song(id=1, energy=1.0)]
    result = adjust_preferences(prefs, liked, TEMPO_RANGE)
    assert result["energy"] == pytest.approx(1.0)


def test_validation_clamp_to_valid_range_lower():
    # Anchor 0.1 -> raw band [-0.15, 0.35]; effective band [0.0, 0.35].
    # Liked average 0.0 -> result 0.0, never below the valid range.
    prefs = make_prefs(acousticness=0.1)
    liked = [make_song(id=1, acousticness=0.0)]
    result = adjust_preferences(prefs, liked, TEMPO_RANGE)
    assert result["acousticness"] == pytest.approx(0.0)


def test_empty_liked_list_returns_prefs_unchanged():
    prefs = make_prefs()
    result = adjust_preferences(prefs, [], TEMPO_RANGE)
    assert result == prefs


def test_single_liked_song_within_band():
    # A liked value inside the band is adopted directly.
    prefs = make_prefs(energy=0.5, valence=0.5, acousticness=0.5, tempo_bpm=120.0)
    liked = [
        make_song(id=1, energy=0.6, valence=0.4, acousticness=0.7, tempo_bpm=110.0)
    ]
    result = adjust_preferences(prefs, liked, TEMPO_RANGE)
    assert result["energy"] == pytest.approx(0.6)
    assert result["valence"] == pytest.approx(0.4)
    assert result["acousticness"] == pytest.approx(0.7)
    assert result["tempo_bpm"] == pytest.approx(110.0)


def test_multiple_liked_songs_are_averaged():
    # Averages: energy (0.4+0.8)/2 = 0.6; tempo (100+130)/2 = 115.
    prefs = make_prefs(energy=0.5, tempo_bpm=120.0)
    liked = [
        make_song(id=1, energy=0.4, tempo_bpm=100.0),
        make_song(id=2, energy=0.8, tempo_bpm=130.0),
    ]
    result = adjust_preferences(prefs, liked, TEMPO_RANGE)
    assert result["energy"] == pytest.approx(0.6)
    assert result["tempo_bpm"] == pytest.approx(115.0)


def test_genre_and_mood_pass_through_unchanged():
    prefs = make_prefs(genre="lofi", mood="chill")
    liked = [make_song(id=1, genre="metal", mood="aggressive", energy=1.0)]
    result = adjust_preferences(prefs, liked, TEMPO_RANGE)
    assert result["genre"] == "lofi"
    assert result["mood"] == "chill"


def test_anchor_stability_no_compounding():
    # Repeated calls always clamp against the ORIGINAL entered anchor,
    # never a previously adjusted result.
    prefs = make_prefs(energy=0.5)
    liked_high = [make_song(id=1, energy=1.0)]
    first = adjust_preferences(prefs, liked_high, TEMPO_RANGE)
    assert first["energy"] == pytest.approx(0.75)

    # Second call with the SAME anchor and another high liked list must not
    # push past the anchor's band (no 0.75 -> 1.0 creep).
    liked_high_again = [
        make_song(id=1, energy=1.0),
        make_song(id=2, energy=1.0),
    ]
    second = adjust_preferences(prefs, liked_high_again, TEMPO_RANGE)
    assert second["energy"] == pytest.approx(0.75)

    # And the anchor dict itself was never mutated.
    assert prefs["energy"] == pytest.approx(0.5)

    # A different liked list stays relative to the anchor as well.
    liked_low = [make_song(id=3, energy=0.0)]
    third = adjust_preferences(prefs, liked_low, TEMPO_RANGE)
    assert third["energy"] == pytest.approx(0.25)


def test_determinism_of_adjust_plus_recommend():
    prefs = make_prefs()
    liked = [
        make_song(id=1, energy=0.7, valence=0.6, tempo_bpm=125.0, acousticness=0.3),
        make_song(id=2, energy=0.3, valence=0.4, tempo_bpm=95.0, acousticness=0.8),
    ]
    catalog = [
        make_song(id=10, title="A", genre="pop", mood="happy", energy=0.8,
                  tempo_bpm=118.0, valence=0.84, acousticness=0.18),
        make_song(id=11, title="B", genre="lofi", mood="chill", energy=0.42,
                  tempo_bpm=98.0, valence=0.56, acousticness=0.71),
        make_song(id=12, title="C", genre="rock", mood="intense", energy=0.91,
                  tempo_bpm=150.0, valence=0.48, acousticness=0.10),
        make_song(id=13, title="D", genre="jazz", mood="relaxed", energy=0.37,
                  tempo_bpm=90.0, valence=0.71, acousticness=0.89),
    ]

    runs = []
    for _ in range(10):
        adjusted = adjust_preferences(prefs, liked, TEMPO_RANGE)
        recs = recommend_songs(adjusted, catalog, k=len(catalog))
        runs.append((adjusted, recs))

    first_adjusted, first_recs = runs[0]
    for adjusted, recs in runs[1:]:
        assert adjusted == first_adjusted
        assert recs == first_recs
