"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from recommender import STRATEGIES, load_songs, recommend_songs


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
    high_energy_pop = {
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
    chill_lofi = {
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
    deep_intense_rock = {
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
        print(f"\nTop 5 for genre='{profile['favorite_genre']}' | decade={profile['preferred_decade'] or 'any'} | tags={profile['preferred_mood_tags']}:")
        for song, score, explanation in recommendations:
            print(f"  {song['title']} by {song['artist']} — Score: {score:.2f}")
            print(f"  Because: {explanation}")
        print("----" * 10)

    # -------------------------------------------------------------------------
    # Run new profiles under "trending_nostalgia" to highlight the new features
    # -------------------------------------------------------------------------
    nostalgia_strategy = STRATEGIES["trending_nostalgia"]

    print(f"\n{'====' * 10}")
    print(f"  NEW PROFILES  —  strategy: 'trending_nostalgia'")
    print(f"{'====' * 10}")
    for profile in [nineties_rave_fan, nostalgic_vibes]:
        recommendations = recommend_songs(profile, songs, k=5, strategy=nostalgia_strategy)
        print(f"\nTop 5 for genre='{profile['favorite_genre']}' | decade={profile['preferred_decade']} | tags={profile['preferred_mood_tags']}:")
        for song, score, explanation in recommendations:
            print(f"  {song['title']} by {song['artist']} — Score: {score:.2f}")
            print(f"  Because: {explanation}")
        print("----" * 10)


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
        print(f"\nTop 5 (diverse) for genre='{profile['favorite_genre']}' | decade={profile['preferred_decade'] or 'any'} | tags={profile['preferred_mood_tags']}:")
        for song, score, explanation in recommendations:
            print(f"  {song['title']} by {song['artist']} — Score: {score:.2f}")
            print(f"  Because: {explanation}")
        print("----" * 10)


if __name__ == "__main__":
    main()