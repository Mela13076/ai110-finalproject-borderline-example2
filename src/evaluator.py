"""
Reliability evaluation harness for the Music Recommender.

Runs a set of labeled user profiles through recommend_songs() and checks
whether the top result matches expected criteria (genre, decade).
This is an offline evaluation approach: real profiles from the app with
known-good expected outputs, used to verify that the scoring function
behaves as intended.
"""

from recommender import recommend_songs, STRATEGIES


# ---------------------------------------------------------------------------
# Evaluation helpers
# ---------------------------------------------------------------------------

def _check_result(top_song: dict, expected: dict) -> tuple:
    """Return (passed: bool, reason: str) for a single test case."""
    if expected.get("expected_genre"):
        if top_song["genre"] != expected["expected_genre"]:
            return False, f"expected genre={expected['expected_genre']}, got {top_song['genre']}"
    if expected.get("expected_decade"):
        if top_song["release_decade"] != expected["expected_decade"]:
            return False, f"expected decade={expected['expected_decade']}, got {top_song['release_decade']}"
    return True, "ok"


def run_evaluation(songs: list, test_cases: list, strategy: dict = None) -> None:
    """
    Run a list of labeled test cases and print a pass/fail summary.

    Each test case is a dict with keys:
      "label"          — display name
      "profile"        — user prefs dict (same format used by recommend_songs)
      "expected_genre" — expected top song genre, or None to skip
      "expected_decade"— expected top song release_decade, or None to skip

    Reuses recommend_songs() from the existing recommender — this evaluates
    the same scoring logic used everywhere else in the app.
    """
    if strategy is None:
        strategy = STRATEGIES["balanced"]

    print("\n" + "=" * 60)
    print("  RELIABILITY EVALUATION")
    print("=" * 60)

    passed = 0
    for case in test_cases:
        results = recommend_songs(case["profile"], songs, k=1, strategy=strategy)
        top_song, top_score, _ = results[0]

        ok, reason = _check_result(top_song, case)
        status = "PASS" if ok else "FAIL"
        if ok:
            passed += 1

        # Rough confidence: raw score scaled to 0–1 (max ~10 pts across all weights)
        confidence = round(min(top_score / 10.0, 1.0), 2)
        print(
            f"  [{status}]  {case['label']:<25}  "
            f"top={top_song['title']!r:<22}  "
            f"conf={confidence}  ({reason})"
        )

    total = len(test_cases)
    accuracy = passed / total * 100
    print("-" * 60)
    print(f"  Accuracy: {passed}/{total} ({accuracy:.0f}%)")
    print("=" * 60)
