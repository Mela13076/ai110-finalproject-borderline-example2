"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

import textwrap

from recommender import STRATEGIES, load_songs, recommend_songs
from evaluator import run_evaluation


# ---------------------------------------------------------------------------
# Table formatting helper for Challenge 4
# ---------------------------------------------------------------------------

COL_WIDTHS = {"rank": 3, "title": 28, "artist": 18, "score": 5, "reasons": 50}


def _make_divider(char="-") -> str:
    parts = [char * (w + 2) for w in COL_WIDTHS.values()]
    return "+" + "+".join(parts) + "+"


def _make_row(rank: str, title: str, artist: str, score: str, reasons: str) -> list[str]:
    """Return one or more lines for a table row, wrapping long fields."""
    title_lines   = textwrap.wrap(title,   COL_WIDTHS["title"])   or [""]
    artist_lines  = textwrap.wrap(artist,  COL_WIDTHS["artist"])  or [""]
    reasons_lines = textwrap.wrap(reasons, COL_WIDTHS["reasons"]) or [""]

    n = max(len(title_lines), len(artist_lines), len(reasons_lines))
    title_lines   += [""] * (n - len(title_lines))
    artist_lines  += [""] * (n - len(artist_lines))
    reasons_lines += [""] * (n - len(reasons_lines))

    lines = []
    for i in range(n):
        r  = rank  if i == 0 else ""
        sc = score if i == 0 else ""
        lines.append(
            "| {rank:<{rw}} | {title:<{tw}} | {artist:<{aw}} | {score:<{sw}} | {reasons:<{esw}} |".format(
                rank=r,    rw=COL_WIDTHS["rank"],
                title=title_lines[i],   tw=COL_WIDTHS["title"],
                artist=artist_lines[i], aw=COL_WIDTHS["artist"],
                score=sc,  sw=COL_WIDTHS["score"],
                reasons=reasons_lines[i], esw=COL_WIDTHS["reasons"],
            )
        )
    return lines


def print_recommendations_table(profile: dict, recommendations: list, label: str = "") -> None:
    """Print recommendations as a formatted ASCII table."""
    genre  = profile["favorite_genre"]
    decade = profile.get("preferred_decade") or "any"
    tags   = profile.get("preferred_mood_tags") or []

    print(f"\nTop {len(recommendations)} for genre='{genre}' | decade={decade} | tags={tags}:")
    if label:
        print(f"  [{label}]")

    divider = _make_divider()
    header_lines = _make_row("#", "Title", "Artist", "Score", "Reasons")

    print(divider)
    for line in header_lines:
        print(line)
    print(_make_divider("="))

    for i, (song, score, explanation) in enumerate(recommendations, 1):
        for line in _make_row(str(i), song["title"], song["artist"], f"{score:.2f}", explanation):
            print(line)
        print(divider)


def main() -> None:
    songs = load_songs("data/songs.csv") 
    print(f"Loaded songs: {len(songs)}")

    #Challenge 2: Create Multiple Scoring Modes
    # Change to "genre_first", "mood_first", "energy_focused", "balanced", or "trending_nostalgia"
    mode = "genre_first"
    strategy = STRATEGIES.get(mode, STRATEGIES["balanced"])

    tempo_min = min(s["tempo_bpm"] for s in songs)
    tempo_max = max(s["tempo_bpm"] for s in songs)

    # -------------------------------------------------------------------------
    # Standard profiles (updated with new extended fields)
    # -------------------------------------------------------------------------
    high_energy_pop = { #user profile for a high-energy pop fan who also values popularity and uplifting moods
        "favorite_genre": "pop",
        "favorite_mood": "happy",
        "target_energy": 0.85,
        "target_tempo": 120,
        "target_valence": 0.80,
        "target_danceability": 0.75,
        "target_acousticness": 0.15,
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        # Extended fields
        "min_popularity": 70,
        "preferred_decade": 2010,
        "preferred_mood_tags": ["euphoric", "uplifting", "motivating"],
    }
    chill_lofi = { #user profile for a chill lofi listener who prefers calm moods and acoustic sounds, with no strong preference for popularity or era
        "favorite_genre": "lofi",
        "favorite_mood": "calm",
        "target_energy": 0.30,
        "target_tempo": 70,
        "target_valence": 0.40,
        "target_danceability": 0.35,
        "target_acousticness": 0.70,
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        # Extended fields
        "min_popularity": 0,
        "preferred_decade": 2020,
        "preferred_mood_tags": ["dreamy", "peaceful", "relaxed"],
    }
    deep_intense_rock = { #user profile for a deep, intense rock fan who prioritizes energy and intensity over popularity, with a preference for aggressive moods and 90s rock
        "favorite_genre": "rock",
        "favorite_mood": "angry",
        "target_energy": 0.90,
        "target_tempo": 140,
        "target_valence": 0.25,
        "target_danceability": 0.45,
        "target_acousticness": 0.10,
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        # Extended fields
        "min_popularity": 0,
        "preferred_decade": 1990,
        "preferred_mood_tags": ["aggressive", "driving", "powerful"],
    }
    conflicting_emotions = {
        "favorite_genre": "pop",
        "favorite_mood": "sad",
        "target_energy": 0.90,
        "target_tempo": 125,
        "target_valence": 0.15,
        "target_danceability": 0.70,
        "target_acousticness": 0.20,
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        # Extended fields — no decade/tag preference to show neutral scoring
        "min_popularity": 0,
        "preferred_decade": 0,
        "preferred_mood_tags": [],
    }
    genre_only_bias = {
        "favorite_genre": "jazz",
        "favorite_mood": "happy",
        "target_energy": 0.50,
        "target_tempo": 100,
        "target_valence": 0.50,
        "target_danceability": 0.50,
        "target_acousticness": 0.50,
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        # Extended fields
        "min_popularity": 0,
        "preferred_decade": 1970,
        "preferred_mood_tags": ["nostalgic", "mellow", "soothing"],
    }

    # -------------------------------------------------------------------------
    # New profiles that showcase the extended attributes
    # -------------------------------------------------------------------------

    # Loves 90s house/electronic — rewards era match + euphoric tags + high popularity
    nineties_rave_fan = {
        "favorite_genre": "house",
        "favorite_mood": "energetic",
        "target_energy": 0.88,
        "target_tempo": 128,
        "target_valence": 0.70,
        "target_danceability": 0.90,
        "target_acousticness": 0.10,
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        "min_popularity": 60,
        "preferred_decade": 1990,
        "preferred_mood_tags": ["euphoric", "driving", "energetic"],
    }

    # Introspective listener — rewards nostalgic/wistful tags regardless of genre
    nostalgic_vibes = {
        "favorite_genre": "folk",
        "favorite_mood": "reflective",
        "target_energy": 0.35,
        "target_tempo": 80,
        "target_valence": 0.45,
        "target_danceability": 0.40,
        "target_acousticness": 0.80,
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        "min_popularity": 0,
        "preferred_decade": 1970,
        "preferred_mood_tags": ["nostalgic", "wistful", "melancholic"],
    }

    # -------------------------------------------------------------------------
    # Run standard profiles under the selected mode
    # -------------------------------------------------------------------------
    standard_profiles = [high_energy_pop, chill_lofi, deep_intense_rock, conflicting_emotions, genre_only_bias]

    print(f"\n{'====' * 10}")
    print(f"  STANDARD PROFILES  —  strategy: '{mode}'")
    print(f"{'====' * 10}")
    for profile in standard_profiles:
        recommendations = recommend_songs(profile, songs, k=5, strategy=strategy)
        print_recommendations_table(profile, recommendations)

    # -------------------------------------------------------------------------
    # Run new profiles under "trending_nostalgia" to highlight the new features
    # -------------------------------------------------------------------------
    nostalgia_strategy = STRATEGIES["trending_nostalgia"]

    print(f"\n{'====' * 10}")
    print(f"  NEW PROFILES  —  strategy: 'trending_nostalgia'")
    print(f"{'====' * 10}")
    for profile in [nineties_rave_fan, nostalgic_vibes]:
        recommendations = recommend_songs(profile, songs, k=5, strategy=nostalgia_strategy)
        print_recommendations_table(profile, recommendations)


    '''-------------------------------------------------------------------------
    Challenge 3: Diversity Penalty
    Run the same standard profiles again, this time with apply_diversity=True.
    The recommender now uses greedy selection: after each pick, any remaining
    candidate whose artist is already in the list is penalized by
    diversity_artist_penalty, and any whose genre is already present is
    penalized by diversity_genre_penalty. This ensures the top-5 results
    come from a variety of artists and genres rather than being dominated by
    a single source.
    
    Prompt rule implemented:
      "If a song's artist is already present in the current top
       recommendations list, subtract diversity_artist_penalty from its
       effective score before selection. If its genre is already present,
       subtract diversity_genre_penalty. Always select the candidate with
       the highest effective score next."
    -------------------------------------------------------------------------'''
    print(f"\n{'====' * 10}")
    print(f"  CHALLENGE 3: DIVERSITY PENALTY  —  strategy: '{mode}'")
    print(f"{'====' * 10}")
    for profile in standard_profiles:
        # Challenge 3: pass apply_diversity=True to activate the penalty logic
        recommendations = recommend_songs(profile, songs, k=5, strategy=strategy, apply_diversity=True)
        print_recommendations_table(profile, recommendations, label="diversity penalty applied")


    # -------------------------------------------------------------------------
    # Reliability Evaluation:
    # Attach expected outcomes to the existing user profiles and verify that
    # the recommender's top result matches for each one.
    # -------------------------------------------------------------------------

    # Intentionally conflicting profile: says "classical" but all numeric
    # preferences (high energy, fast tempo, low acousticness) point to rock/metal.
    # The +2.0 genre bonus is not enough to overcome the numeric mismatch,
    # so the top result will NOT be classical — this case is expected to FAIL.
    classical_wrong_vibe = {
        "favorite_genre": "classical",
        "favorite_mood": "intense",
        "target_energy": 0.92,        # classical song has energy=0.22
        "target_tempo": 155,          # classical song has tempo=68
        "target_valence": 0.3,
        "target_danceability": 0.6,
        "target_acousticness": 0.05,  # classical song has acousticness=0.97
        "tempo_min": tempo_min,
        "tempo_max": tempo_max,
        "min_popularity": 0,
        "preferred_decade": 0,
        "preferred_mood_tags": [],
    }

    eval_cases = [
        {"label": "high_energy_pop",    "profile": high_energy_pop,    "expected_genre": "pop",  "expected_decade": None},
        {"label": "chill_lofi",         "profile": chill_lofi,         "expected_genre": "lofi", "expected_decade": None},
        {"label": "deep_intense_rock",  "profile": deep_intense_rock,  "expected_genre": "rock", "expected_decade": None},
        {"label": "conflicting_emotions","profile": conflicting_emotions,"expected_genre": "pop", "expected_decade": None},
        {"label": "genre_only_bias",    "profile": genre_only_bias,    "expected_genre": "jazz", "expected_decade": None},
        {"label": "nineties_rave_fan",  "profile": nineties_rave_fan,  "expected_genre": None,   "expected_decade": 1990},
        {"label": "nostalgic_vibes",       "profile": nostalgic_vibes,       "expected_genre": "folk",      "expected_decade": None},
        {"label": "classical_wrong_vibe",  "profile": classical_wrong_vibe,  "expected_genre": "classical", "expected_decade": None},
    ]
    run_evaluation(songs, eval_cases)


if __name__ == "__main__":
    main()