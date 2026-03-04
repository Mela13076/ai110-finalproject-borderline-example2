from __future__ import annotations
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import csv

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
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool
    # Extended preference fields used by the scoring engine
    target_tempo: float = 120.0
    target_valence: float = 0.5
    target_danceability: float = 0.5
    target_acousticness: float = 0.5
    tempo_min: float = 60.0
    tempo_max: float = 200.0


# ---------------------------------------------------------------------------
# Scoring Strategies
# ---------------------------------------------------------------------------

DEFAULT_STRATEGY = {
    "name": "balanced",
    "genre_bonus": 2.0,
    "mood_bonus": 1.0,
    "w_energy": 1.2,
    "w_tempo": 1.0,
    "w_valence": 1.0,
    "w_dance": 0.9,
    "w_acoustic": 0.9,
}

#Challenge 2: Create Multiple Scoring Modes
STRATEGIES = {
    "balanced": DEFAULT_STRATEGY,
    "genre_first": {
        "name": "genre_first",
        "genre_bonus": 3.0,
        "mood_bonus": 0.5,
        "w_energy": 0.9,
        "w_tempo": 0.8,
        "w_valence": 0.8,
        "w_dance": 0.8,
        "w_acoustic": 0.8,
    },
    "mood_first": {
        "name": "mood_first",
        "genre_bonus": 1.0,
        "mood_bonus": 2.5,
        "w_energy": 0.9,
        "w_tempo": 0.9,
        "w_valence": 1.0,
        "w_dance": 0.9,
        "w_acoustic": 0.9,
    },
    "energy_focused": {
        "name": "energy_focused",
        "genre_bonus": 0.5,
        "mood_bonus": 0.5,
        "w_energy": 2.0,
        "w_tempo": 1.2,
        "w_valence": 0.7,
        "w_dance": 0.8,
        "w_acoustic": 0.7,
    },
}


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _closeness(song_value: float, target_value: float, weight: float) -> float:
    """
    Returns weighted closeness score:
    weight * (1 - abs(song_value - target_value))
    Assumes song_value and target_value are in [0, 1].
    """
    return weight * (1.0 - abs(song_value - target_value))


def _score_song_dict(user_prefs: Dict, song: Dict, strategy: Dict = DEFAULT_STRATEGY) -> Tuple[float, List[str]]:
    """
    Scores a single song dict against a user prefs dict.
    Returns (total_score, reasons).
    """
    score = 0.0
    reasons: List[str] = []

    # Categorical bonuses
    if song["genre"] == user_prefs["favorite_genre"]:
        score += strategy["genre_bonus"]
        reasons.append(f"genre match (+{strategy['genre_bonus']:.1f})")

    if song["mood"] == user_prefs["favorite_mood"]:
        score += strategy["mood_bonus"]
        reasons.append(f"mood match (+{strategy['mood_bonus']:.1f})")

    # Numeric similarity
    energy_pts = _closeness(song["energy"], user_prefs["target_energy"], strategy["w_energy"])
    score += energy_pts
    reasons.append(f"energy closeness (+{energy_pts:.2f})")

    valence_pts = _closeness(song["valence"], user_prefs.get("target_valence", 0.5), strategy["w_valence"])
    score += valence_pts
    reasons.append(f"valence closeness (+{valence_pts:.2f})")

    dance_pts = _closeness(song["danceability"], user_prefs.get("target_danceability", 0.5), strategy["w_dance"])
    score += dance_pts
    reasons.append(f"danceability closeness (+{dance_pts:.2f})")

    acoustic_pts = _closeness(song["acousticness"], user_prefs.get("target_acousticness", 0.5), strategy["w_acoustic"])
    score += acoustic_pts
    reasons.append(f"acousticness closeness (+{acoustic_pts:.2f})")

    # Normalize tempo BPM -> [0, 1]
    tempo_min = user_prefs.get("tempo_min", 60.0)
    tempo_max = user_prefs.get("tempo_max", 200.0)
    tempo_range = tempo_max - tempo_min if tempo_max != tempo_min else 1

    song_tempo_norm = (song["tempo_bpm"] - tempo_min) / tempo_range
    target_tempo_norm = (user_prefs.get("target_tempo", 120.0) - tempo_min) / tempo_range

    tempo_pts = _closeness(song_tempo_norm, target_tempo_norm, strategy["w_tempo"])
    score += tempo_pts
    reasons.append(f"tempo closeness (+{tempo_pts:.2f})")

    return score, reasons


def _profile_to_dict(user: UserProfile) -> Dict:
    """Converts a UserProfile dataclass to the dict format used by the scoring engine."""
    return {
        "favorite_genre": user.favorite_genre,
        "favorite_mood": user.favorite_mood,
        "target_energy": user.target_energy,
        "target_valence": user.target_valence,
        "target_danceability": user.target_danceability,
        "target_acousticness": user.target_acousticness if user.likes_acoustic else max(0.0, user.target_acousticness - 0.2),
        "target_tempo": user.target_tempo,
        "tempo_min": user.tempo_min,
        "tempo_max": user.tempo_max,
    }


def _song_to_dict(song: Song) -> Dict:
    """Converts a Song dataclass to a plain dict."""
    return {
        "id": song.id,
        "title": song.title,
        "artist": song.artist,
        "genre": song.genre,
        "mood": song.mood,
        "energy": song.energy,
        "tempo_bpm": song.tempo_bpm,
        "valence": song.valence,
        "danceability": song.danceability,
        "acousticness": song.acousticness,
    }


# ---------------------------------------------------------------------------
# OOP Interface (required by tests/test_recommender.py)
# ---------------------------------------------------------------------------

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """

    def __init__(self, songs: List[Song], strategy: Dict = DEFAULT_STRATEGY):
        self.songs = songs
        self.strategy = strategy

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Returns the top-k Song objects ranked by score."""
        user_prefs = _profile_to_dict(user)

        scored = []
        for song in self.songs:
            song_dict = _song_to_dict(song)
            score, _ = _score_song_dict(user_prefs, song_dict, self.strategy)
            scored.append((song, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return [song for song, _ in scored[:k]]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Returns a human-readable explanation of why a song was recommended."""
        user_prefs = _profile_to_dict(user)
        song_dict = _song_to_dict(song)
        _, reasons = _score_song_dict(user_prefs, song_dict, self.strategy)
        return f'"{song.title}" by {song.artist} was recommended because: ' + ", ".join(reasons)


# ---------------------------------------------------------------------------
# Functional Interface (required by src/main.py)
# ---------------------------------------------------------------------------

def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file.
    Required by src/main.py
    """
    songs = []
    print(f"Loading songs from {csv_path}...")

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            song = {
                "id": int(row["id"]),
                "title": row["title"],
                "artist": row["artist"],
                "genre": row["genre"],
                "mood": row["mood"],
                "energy": float(row["energy"]),
                "tempo_bpm": int(row["tempo_bpm"]),
                "valence": float(row["valence"]),
                "danceability": float(row["danceability"]),
                "acousticness": float(row["acousticness"]),
            }
            songs.append(song)

    return songs


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5, strategy: Dict = DEFAULT_STRATEGY) -> List[Tuple[Dict, float, str]]:
    """
    Functional implementation of the recommendation logic.
    Required by src/main.py

    Returns a list of (song_dict, score, explanation) tuples, ranked best-first.
    """
    scored = []

    for song in songs:
        score, reasons = _score_song_dict(user_prefs, song, strategy)
        explanation = ", ".join(reasons)
        scored.append((song, score, explanation))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:k]