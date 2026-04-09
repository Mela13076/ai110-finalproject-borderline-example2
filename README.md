# 🎵 Music Recommender Simulation (Borderline README)

## Project Summary

This project extends the music recommender system by adding a reliability evaluation feature. The recommender suggests songs based on user preferences like genre, mood, and energy. The new feature runs predefined test profiles and checks whether the top recommendation matches expected results.

This helps verify that the scoring logic behaves as intended.


## Original Project

The original project built a simple music recommender that scored songs using user preferences and returned the top results. Songs were ranked using features such as genre, mood, and energy.

The system produced recommendations and short explanations but did not measure whether the recommendations were correct.


## New AI Feature: Reliability Evaluation

This project adds a simple evaluation harness that tests the recommender using predefined user profiles. For each profile, the system checks if the top recommendation matches an expected genre or decade.

The evaluation prints pass/fail results and an overall accuracy score to help identify when scoring logic does not match expectations.


## How the System Works

1. Load songs from CSV dataset
2. Score songs using user preferences
3. Sort songs by score
4. Return top recommendations
5. Run evaluation tests
6. Print pass/fail results

---

## Setup

Install dependencies:

```
pip install -r requirements.txt
```

Run the project:

```
python main.py
```



## Example Interaction

User Profile:

```
favorite_genre = pop
target_energy = 0.8
```

Output:

```
Sunrise City - Score: 2.84
Because: genre match, energy is close
```

Evaluation:

```
[PASS] Pop Fan
Accuracy: 1/1
```



## Testing Summary

The evaluation harness tests multiple user profiles and checks if recommendations match expected results. Most profiles passed, but some failed when numeric features outweighed genre matching. This showed the scoring weights could affect recommendation behavior.

---



