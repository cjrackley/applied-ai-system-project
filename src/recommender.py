import csv
import heapq
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, asdict

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py

    The first four fields are the starter fields. The optional targets let a
    profile express the full taste vector (valence, tempo) used by the scorer.
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool
    target_valence: Optional[float] = None
    target_tempo_bpm: Optional[float] = None


# --- Scoring configuration ---------------------------------------------------
# Each feature is turned into a [0, 1] "how well does this match the user" score,
# then blended with these weights (which sum to 1.0). See README "Feature scoring
# rules & weights". danceability is intentionally excluded.
FEATURE_WEIGHTS: Dict[str, float] = {
    "energy": 0.20,
    "valence": 0.20,
    "acousticness": 0.15,
    "tempo_bpm": 0.15,
    "genre": 0.15,
    "mood": 0.15,
}

# Fallback tempo range when the catalog isn't available to derive one.
DEFAULT_TEMPO_RANGE: Tuple[float, float] = (60.0, 200.0)


def _numeric_match(pref: float, value: float, lo: float, hi: float) -> float:
    """
    Score a numeric feature by closeness to the user's preference.
    Both values are normalized into [0, 1] using (x - lo) / (hi - lo), then the
    score is 1 - |difference| so that the score peaks when value == pref.
    """
    if hi <= lo:
        return 1.0
    p = (pref - lo) / (hi - lo)
    v = (value - lo) / (hi - lo)
    return max(0.0, 1.0 - abs(p - v))


def _categorical_match(pref: str, value: str) -> float:
    """Exact match -> 1.0, otherwise 0.0 (case/whitespace insensitive)."""
    return 1.0 if str(pref).strip().lower() == str(value).strip().lower() else 0.0


def _tempo_bounds(songs: List[Dict]) -> Tuple[float, float]:
    """Derive the tempo normalization range from the catalog itself."""
    tempos = [float(s["tempo_bpm"]) for s in songs if "tempo_bpm" in s]
    if not tempos:
        return DEFAULT_TEMPO_RANGE
    lo, hi = min(tempos), max(tempos)
    return (lo, hi) if hi > lo else DEFAULT_TEMPO_RANGE


class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def _prefs(self, user: UserProfile) -> Dict:
        """Translate a UserProfile into the feature-preference dict the scorer uses."""
        prefs: Dict = {
            "genre": user.favorite_genre,
            "mood": user.favorite_mood,
            "energy": user.target_energy,
            # A boolean "likes acoustic" becomes a closeness target of 1.0 / 0.0.
            "acousticness": 1.0 if user.likes_acoustic else 0.0,
        }
        if user.target_valence is not None:
            prefs["valence"] = user.target_valence
        if user.target_tempo_bpm is not None:
            prefs["tempo_bpm"] = user.target_tempo_bpm
        return prefs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        prefs = self._prefs(user)
        bounds = _tempo_bounds([asdict(s) for s in self.songs])
        scored = [
            (score_song(prefs, asdict(song), bounds)[0], song)
            for song in self.songs
        ]
        # nlargest keys on the score only, so Song objects are never compared.
        top = heapq.nlargest(k, scored, key=lambda pair: pair[0])
        return [song for _, song in top]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        prefs = self._prefs(user)
        bounds = _tempo_bounds([asdict(s) for s in self.songs])
        score, reasons = score_song(prefs, asdict(song), bounds)
        if reasons:
            return f"'{song.title}' scores {score:.2f} because " + ", ".join(reasons) + "."
        return f"'{song.title}' scores {score:.2f} as the closest overall match."


def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file into a list of dicts with typed values.
    Required by src/main.py
    """
    songs: List[Dict] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append({
                "id": int(row["id"]),
                "title": row["title"],
                "artist": row["artist"],
                "genre": row["genre"],
                "mood": row["mood"],
                "energy": float(row["energy"]),
                "tempo_bpm": float(row["tempo_bpm"]),
                "valence": float(row["valence"]),
                "danceability": float(row["danceability"]),
                "acousticness": float(row["acousticness"]),
            })
    return songs


def score_song(
    user_prefs: Dict, song: Dict, tempo_bounds: Optional[Tuple[float, float]] = None
) -> Tuple[float, List[str]]:
    """
    Score a single song against a user's taste preferences.

    Every feature the user expresses a preference for is turned into a [0, 1]
    "how close is this song" match score, then blended with FEATURE_WEIGHTS. The
    weights are renormalized over only the features present in user_prefs, so a
    partial profile still yields a score in [0, 1]. Returns (score, reasons),
    where reasons describe the features that matched strongly.

    tempo_bounds is the (min, max) range used to normalize tempo: derived from
    the catalog when called via recommend_songs, or DEFAULT_TEMPO_RANGE standalone.
    """
    tmin, tmax = tempo_bounds if tempo_bounds is not None else DEFAULT_TEMPO_RANGE

    weighted_sum = 0.0
    used_weight = 0.0
    reasons: List[str] = []

    for feature, weight in FEATURE_WEIGHTS.items():
        pref = user_prefs.get(feature)
        if pref is None:  # user has no preference for this feature -> skip it
            continue
        value = song[feature]

        if feature in ("genre", "mood"):
            match = _categorical_match(pref, value)
            if match == 1.0:
                reasons.append(f"{feature} matches ({value})")
        elif feature == "tempo_bpm":
            match = _numeric_match(float(pref), float(value), tmin, tmax)
            if match >= 0.85:
                reasons.append(f"tempo close ({float(value):.0f} vs {float(pref):.0f} bpm)")
        else:  # energy, valence, acousticness already live on a 0-1 scale
            match = _numeric_match(float(pref), float(value), 0.0, 1.0)
            if match >= 0.85:
                reasons.append(f"{feature} close ({float(value):.2f} vs {float(pref):.2f})")

        weighted_sum += weight * match
        used_weight += weight

    score = weighted_sum / used_weight if used_weight else 0.0
    return score, reasons


def recommend_songs(
    user_prefs: Dict, songs: List[Dict], k: int = 5
) -> List[Tuple[Dict, float, str]]:
    """
    Functional implementation of the recommendation logic.
    Returns a ranked list of (song_dict, score, explanation).
    Required by src/main.py
    """
    bounds = _tempo_bounds(songs)
    scored: List[Tuple[Dict, float, str]] = []
    for song in songs:
        score, reasons = score_song(user_prefs, song, bounds)
        explanation = ", ".join(reasons) if reasons else "closest overall match"
        scored.append((song, score, explanation))
    # Top-k by score; keying on the score alone avoids comparing song dicts on ties.
    return heapq.nlargest(k, scored, key=lambda item: item[1])
