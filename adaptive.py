"""Adaptive preference-adjustment logic for the music recommender.

Implements the pure function ``adjust_preferences`` described in
docs/build_spec.md. The function nudges the user's numeric preferences
toward the average of their liked songs, bounded by a band of +/-25% of
each attribute's total range around the anchor (the user's ENTERED
preferences), then clamped to the attribute's valid range.
"""

# Attributes adjusted by the adaptive logic that live on a fixed 0-1 scale.
UNIT_RANGE_ATTRS = ("energy", "valence", "acousticness")

# Fraction of an attribute's total range used as the adjustment band offset.
BAND_FRACTION = 0.25


def _clamp(value: float, lo: float, hi: float) -> float:
    return min(max(value, lo), hi)


def adjust_preferences(
    user_prefs: dict,
    liked_songs: list[dict],
    tempo_range: tuple[float, float],
) -> dict:
    """Return a new prefs dict adjusted toward the liked songs' averages.

    ``user_prefs`` is always the ANCHOR: the user's entered preferences,
    never a previously adjusted result. ``tempo_range`` is the catalog's
    (min BPM, max BPM).

    Rules:
    - Only numeric prefs are adjusted: energy, valence, tempo_bpm,
      acousticness. genre and mood pass through unchanged.
    - Each adjusted value is clamp(liked_avg, anchor - band, anchor + band),
      where band is 25% of the attribute's total range, then clamped again
      to the attribute's valid range.
    - Empty liked_songs returns the prefs unchanged.
    - Pure: no UI, no global state, no I/O.
    """
    if not liked_songs:
        return dict(user_prefs)

    tempo_lo, tempo_hi = float(tempo_range[0]), float(tempo_range[1])
    valid_ranges = {attr: (0.0, 1.0) for attr in UNIT_RANGE_ATTRS}
    valid_ranges["tempo_bpm"] = (tempo_lo, tempo_hi)

    adjusted = dict(user_prefs)
    for attr, (lo, hi) in valid_ranges.items():
        if attr not in user_prefs:
            continue
        anchor = float(user_prefs[attr])
        band_offset = BAND_FRACTION * (hi - lo)
        liked_avg = sum(float(s[attr]) for s in liked_songs) / len(liked_songs)
        value = _clamp(liked_avg, anchor - band_offset, anchor + band_offset)
        value = _clamp(value, lo, hi)
        adjusted[attr] = value
    return adjusted
