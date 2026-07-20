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
    # Taste profile modeled on "Feel Good Inc" by Gorillaz.
    user_prefs = {
        "genre": "alternative",
        "mood": "moody",
        "energy": 0.70,
        "valence": 0.77,
        "acousticness": 0.01,
        "tempo_bpm": 139,
    }

    recommendations = recommend_songs(user_prefs, songs, k=5)

    print("\nTop recommendations:\n")
    for rec in recommendations:
        # You decide the structure of each returned item.
        # A common pattern is: (song, score, explanation)
        song, score, explanation = rec
        print(f"{song['title']} - Score: {score:.2f}")
        print(f"Because: {explanation}")
        print()


if __name__ == "__main__":
    main()
