"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from recommender import load_songs, recommend_songs


def main() -> None:
    songs = load_songs("data/songs.csv")

    print("Total songs: " + str(len(songs)))
    print("Listed Songs")
    for song in songs:
        print(f"{song['title']}")
        print()
    # A few taste profiles, each leaning toward a different genre. The numeric
    # values are chosen to sit near that genre's tracks in the catalog.
    profiles = {
        "Rock fan": {
            "genre": "rock",
            "mood": "intense",
            "energy": 0.90,
            "valence": 0.45,
            "acousticness": 0.10,
            "tempo_bpm": 150,
        },
        "Pop fan": {
            "genre": "pop",
            "mood": "happy",
            "energy": 0.80,
            "valence": 0.85,
            "acousticness": 0.15,
            "tempo_bpm": 120,
        },
        "Jazz fan": {
            "genre": "jazz",
            "mood": "relaxed",
            "energy": 0.38,
            "valence": 0.70,
            "acousticness": 0.88,
            "tempo_bpm": 90,
        },
    }

    for name, user_prefs in profiles.items():
        print(f"\n=== {name} — top recommendations ===\n")
        for song, score, explanation in recommend_songs(user_prefs, songs, k=5):
            print(f"{song['title']} - Score: {score:.2f}")
            print(f"Because: {explanation}")
            print()


if __name__ == "__main__":
    main()
