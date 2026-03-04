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
    # Extended attributes for Challenge 1
    popularity: int = 50               # 0–100 chart/stream popularity score
    release_decade: int = 2000         # e.g. 1980, 1990, 2000, 2010, 2020
    mood_tags: str = ""                # comma-separated detail tags, e.g. "euphoric,uplifting"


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
    # New preference fields for extended attributes
    min_popularity: int = 0            # minimum popularity threshold (0 = no filter)
    preferred_decade: int = 0          # 0 = no preference; else e.g. 1990, 2010
    preferred_mood_tags: List[str] = None  # e.g. ["nostalgic", "euphoric"]

    def __post_init__(self):
        if self.preferred_mood_tags is None:
            self.preferred_mood_tags = []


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
    # Extended attribute weights
    "w_popularity": 0.5,       # reward for normalized popularity (0–1 → 0–0.5 pts)
    "decade_bonus": 1.0,       # flat bonus when song's decade matches preferred_decade
    "mood_tag_bonus": 0.6,     # bonus per matching detailed mood tag
    # Challenge 3: Diversity Penalty — subtracted from a song's effective score when
    # its artist or genre is already present in the top recommendations list, preventing
    # the same artist or genre from dominating results.
    "diversity_artist_penalty": 1.5,   # penalty when song's artist is already selected
    "diversity_genre_penalty": 0.5,    # penalty when song's genre is already selected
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
        "w_popularity": 0.4,
        "decade_bonus": 0.8,
        "mood_tag_bonus": 0.4,
        # Challenge 3: Diversity Penalty weights for this strategy
        "diversity_artist_penalty": 1.5,
        "diversity_genre_penalty": 0.5,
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
        "w_popularity": 0.4,
        "decade_bonus": 0.8,
        "mood_tag_bonus": 1.2,  # mood tags matter more in mood_first
        # Challenge 3: Diversity Penalty weights for this strategy
        "diversity_artist_penalty": 1.5,
        "diversity_genre_penalty": 0.5,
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
        "w_popularity": 0.3,
        "decade_bonus": 0.5,
        "mood_tag_bonus": 0.3,
        # Challenge 3: Diversity Penalty weights for this strategy
        "diversity_artist_penalty": 1.5,
        "diversity_genre_penalty": 0.5,
    },
    # New strategy: surfaces trending/popular songs from a preferred era
    "trending_nostalgia": {
        "name": "trending_nostalgia",
        "genre_bonus": 1.0,
        "mood_bonus": 1.0,
        "w_energy": 0.8,
        "w_tempo": 0.7,
        "w_valence": 0.8,
        "w_dance": 0.8,
        "w_acoustic": 0.7,
        "w_popularity": 1.5,    # heavily rewards popular songs
        "decade_bonus": 2.0,    # large bonus for matching the preferred decade
        "mood_tag_bonus": 0.8,
        # Challenge 3: Diversity Penalty weights for this strategy
        "diversity_artist_penalty": 1.5,
        "diversity_genre_penalty": 0.5,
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

    # --- Extended attribute scoring ---

    # Popularity: normalized (0–100 → 0.0–1.0) weighted reward.
    # Songs with higher popularity get more points; w_popularity scales the ceiling.
    w_pop = strategy.get("w_popularity", 0.5)
    popularity_pts = (song.get("popularity", 50) / 100.0) * w_pop
    score += popularity_pts
    reasons.append(f"popularity {song.get('popularity', 50)}/100 (+{popularity_pts:.2f})")

    # Release decade: flat bonus when the song's decade matches the user's preference.
    preferred_decade = user_prefs.get("preferred_decade", 0)
    if preferred_decade and song.get("release_decade", 0) == preferred_decade:
        decade_bonus = strategy.get("decade_bonus", 1.0)
        score += decade_bonus
        reasons.append(f"{preferred_decade}s era match (+{decade_bonus:.1f})")

    # Mood tags: each overlapping tag between song and user preferences earns a bonus.
    # Formula: score += mood_tag_bonus * number_of_matching_tags
    song_tags_raw = song.get("mood_tags", "")
    song_tags = {t.strip() for t in song_tags_raw.split(",") if t.strip()}
    user_tags = set(user_prefs.get("preferred_mood_tags", []))
    matching_tags = song_tags & user_tags
    if matching_tags:
        tag_bonus = strategy.get("mood_tag_bonus", 0.6) * len(matching_tags)
        score += tag_bonus
        reasons.append(f"mood tags {{{', '.join(sorted(matching_tags))}}} (+{tag_bonus:.2f})")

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
        "min_popularity": user.min_popularity,
        "preferred_decade": user.preferred_decade,
        "preferred_mood_tags": list(user.preferred_mood_tags),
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
        "popularity": song.popularity,
        "release_decade": song.release_decade,
        "mood_tags": song.mood_tags,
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
                # Extended attributes (graceful fallback if column is absent)
                "popularity": int(row["popularity"]) if "popularity" in row else 50,
                "release_decade": int(row["release_decade"]) if "release_decade" in row else 2000,
                "mood_tags": row["mood_tags"] if "mood_tags" in row else "",
            }
            songs.append(song)

    return songs


def recommend_songs(
    user_prefs: Dict,
    songs: List[Dict],
    k: int = 5,
    strategy: Dict = DEFAULT_STRATEGY,
    apply_diversity: bool = False,
) -> List[Tuple[Dict, float, str]]:
    """
    Functional implementation of the recommendation logic.
    Required by src/main.py

    Returns a list of (song_dict, score, explanation) tuples, ranked best-first.

    Challenge 3 — Diversity Penalty:
    When apply_diversity=True, songs are selected greedily rather than by a
    straight sort.  Before each pick, any candidate whose artist is already
    represented in the selected list has its effective score reduced by
    strategy["diversity_artist_penalty"], and any candidate whose genre is
    already represented is reduced by strategy["diversity_genre_penalty"].
    This prevents a single artist or genre from dominating the top results
    while still surfacing the highest-quality diverse recommendations.
    """
    # Score every song once using the standard scoring function
    scored: List[Tuple[Dict, float, List[str]]] = []
    for song in songs:
        score, reasons = _score_song_dict(user_prefs, song, strategy)
        scored.append((song, score, reasons))

    scored.sort(key=lambda x: x[1], reverse=True)

    if not apply_diversity:
        # Standard path: return the k highest-scoring songs with no diversity check
        return [(song, score, ", ".join(reasons)) for song, score, reasons in scored[:k]]

    # Challenge 3: Diversity Penalty — greedy selection that penalizes repeated
    # artists and genres so the final list represents a variety of sources.
    artist_penalty = strategy.get("diversity_artist_penalty", 1.5)
    genre_penalty = strategy.get("diversity_genre_penalty", 0.5)

    selected: List[Tuple[Dict, float, str]] = []
    selected_artists: set = set()
    selected_genres: set = set()
    remaining = list(scored)   # mutable working copy

    while len(selected) < k and remaining:
        # Find the candidate with the highest *effective* score after applying
        # diversity penalties for artists/genres already in the selected list.
        best_idx = 0
        best_effective = float("-inf")

        for i, (song, score, _) in enumerate(remaining):
            effective = score
            # Challenge 3: subtract artist penalty if artist already picked
            if song["artist"] in selected_artists:
                effective -= artist_penalty
            # Challenge 3: subtract genre penalty if genre already picked
            if song["genre"] in selected_genres:
                effective -= genre_penalty
            if effective > best_effective:
                best_effective = effective
                best_idx = i

        song, _, reasons = remaining.pop(best_idx)

        # Build explanation, appending penalty notes so results are transparent
        penalty_notes = []
        if song["artist"] in selected_artists:
            penalty_notes.append(f"artist repeat penalty (-{artist_penalty:.1f})")
        if song["genre"] in selected_genres:
            penalty_notes.append(f"genre repeat penalty (-{genre_penalty:.1f})")

        explanation = ", ".join(reasons)
        if penalty_notes:
            explanation += " | diversity penalties: " + ", ".join(penalty_notes)

        selected_artists.add(song["artist"])
        selected_genres.add(song["genre"])
        selected.append((song, best_effective, explanation))

    return selected