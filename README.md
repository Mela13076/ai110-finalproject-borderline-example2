# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

## How The System Works

Real-world recommendation systems like Spotify or Apple Music analyze user behavior and content attributes to predict what a user will enjoy next. This project simulates a **content-based recommendation approach** by building a user profile from preferred song features (genre, mood, etc.) and comparing it against available songs. Rather than tracking listening history across users (collaborative filtering), it focuses purely on audio attributes — making recommendations explainable and transparent.

The system uses features from `data/songs.csv` including `genre`, `mood`, `energy`, `tempo_bpm`, `valence`, `danceability`, and `acousticness`.

### Algorithm Recipe

Each song is scored against the user's target preferences using the following logic:

- **Genre match** → bonus points
- **Mood match** → bonus points  
- **Numeric features** (energy, valence, danceability, acousticness, normalized tempo) → scored by closeness using `1 - abs(song_value - target_value)`

Songs are ranked by total score, and the highest-scoring songs are recommended. This rewards similarity to the user's preferences rather than simply favoring higher or lower values.

### Song and UserProfile Features

- `Song`: genre, mood, energy, tempo_bpm, valence, danceability, acousticness
- `UserProfile`: target values for each of the above features, used to score and rank candidate songs

### Potential Biases

Because this recommender prioritizes genre and numeric similarity, it may over-recommend songs from the user’s preferred genre and under-recommend tracks from other genres that still match the user’s mood or energy level. The system also relies on predefined feature weights, which can limit discovery and reinforce existing listening patterns instead of encouraging exploration.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

**Multiple Scoring Strategies (Challenge 2)**
I created five strategies — `balanced`, `genre_first`, `mood_first`, `energy_focused`, and `trending_nostalgia` — by adjusting feature weights. Setting `genre_bonus` to 3.0 in `genre_first` caused the system to almost always surface songs from the user's preferred genre, even when mood or energy was a poor match. Dropping it to 0.5 in `energy_focused` let numeric similarity dominate, producing more genre-diverse results.

**Extended Attributes (Challenge 1)**
Adding `popularity`, `release_decade`, and `mood_tags` to each song opened up richer scoring. The `trending_nostalgia` strategy heavily weights `w_popularity` (1.5) and `decade_bonus` (2.0), so running the `nineties_rave_fan` profile against it consistently surfaced high-popularity 1990s tracks even when their genre wasn't a direct match.

**Diversity Penalty (Challenge 3)**
Running the same profiles with `apply_diversity=True` noticeably changed results. The greedy selection loop penalizes repeated artists (−1.5) and genres (−0.5), so the top-5 list for a pop-heavy user shifted from five near-identical pop songs to a spread across pop, indie, and R&B. The trade-off is that individual scores drop slightly when diversity kicks in.

**Conflicting-Emotion Profile**
Testing the `conflicting_emotions` profile (pop genre, sad mood, but high energy and danceability) revealed that the numeric similarity scores for energy and danceability often outweighed the mood bonus, causing upbeat pop tracks to rank higher than genuinely sad ones — a good illustration of how weight choices shape results.

---

## Limitations and Risks

- **Small, static catalog** — the system scores only the songs in `data/songs.csv`. It cannot discover or pull in new tracks, so recommendations become stale quickly.
- **No listening history** — every session treats the user as brand-new. There is no learning from past skips, replays, or ratings, so the profile must be manually tuned.
- **Genre and mood are exact strings** — "Pop" and "pop" would not match, and there is no concept of genre similarity (e.g., indie-pop vs. pop). A user who likes one sub-genre may get zero results for a close variant.
- **Flat popularity reward** — all songs gain points proportional to their raw popularity score, which can unfairly disadvantage niche or independent artists regardless of how well their features match the user's taste.
- **Fixed weights, no personalization loop** — the scoring weights are hand-tuned constants. In a real system, weights would be learned from user feedback; here they reflect the developer's assumptions and may not generalize.
- **Mood-tag sparsity** — if most songs lack `mood_tags` entries, the tag-bonus feature contributes little and the extended scoring effectively reduces to the base features.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this


---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

