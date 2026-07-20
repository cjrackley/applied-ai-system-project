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

Explain your design in plain language.

Some prompts to answer:

- What features does each `Song` use in your system
  - For example: genre, mood, energy, tempo
- What information does your `UserProfile` store
- How does your `Recommender` compute a score for each song
- How do you choose which songs to recommend

Each song uses all features except danceability, since danceability is mostly subjective. Energy, valence, acousticness, and tempo are numerical values wheras genre and mood are categorical. In order to put them all on a numerical value, mood and genre get a 1 if they match the song's mood/genre and a 0 if not. 

The recommender takes the difference of the 2 songs feature values and subtracts it from 1, the categorical features are marked with 1 or 0. then the results of these are multiplied by the weight of the feature. All of these values are added which should be between 0 and 1. Scores close to 1 means a match, closer to 0 doesn't match.

### Feature scoring rules & weights

| Feature | Type | Match score formula (→ `[0,1]`) | Weight |
|---|---|---|---|
| **energy** | numeric (0–1) | `1 − |pref − value|` | 0.20 |
| **valence** | numeric (0–1) | `1 − |pref − value|` | 0.20 |
| **acousticness** | numeric (0–1) | `1 − |pref − value|` | 0.15 |
| **tempo_bpm** | numeric (60–152) | `1 − |norm(pref) − norm(value)|`, where `norm(x) = (x − 60) / 92` | 0.15 |
| **genre** | categorical | `1 if value == pref else 0` | 0.15 |
| **mood** | categorical | `1 if value == pref else 0` | 0.15 |
| | | **total weight** | **1.00** |

Because every match score is in `[0,1]` and the weights sum to `1`, the final score is always in `[0,1]` — where `1.0` means a perfect match on every feature.

### Worked example — Sunrise City vs. an "upbeat happy pop" profile

Preferences: `energy 0.80`, `valence 0.80`, `acousticness 0.20`, `tempo 120`, `genre pop`, `mood happy`.

| Feature | pref | song value | match score | × weight = contribution |
|---|---|---|---|---|
| energy | 0.80 | 0.82 | `1 − 0.02` = 0.98 | 0.20 × 0.98 = **0.196** |
| valence | 0.80 | 0.84 | `1 − 0.04` = 0.96 | 0.20 × 0.96 = **0.192** |
| acousticness | 0.20 | 0.18 | `1 − 0.02` = 0.98 | 0.15 × 0.98 = **0.147** |
| tempo | 120→0.652 | 118→0.630 | `1 − 0.022` = 0.978 | 0.15 × 0.978 = **0.147** |
| genre | pop | pop | match = 1 | 0.15 × 1 = **0.150** |
| mood | happy | happy | match = 1 | 0.15 × 1 = **0.150** |
| | | | **final** | **≈ 0.982** |

You can include a simple diagram or bullet list if helpful.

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

## Sample Recommendation Output

Paste a sample of your recommender's output here as a text block so a reader can see what it produces:

```
Total songs: 20
Listed Songs
Sunrise City

Midnight Coding

Storm Runner

Library Rain

Gym Hero

Spacewalk Thoughts

Coffee Shop Stories

Night Drive Loop

Focus Flow

Rooftop Lights

Empire of Dust

Golden Hour Slowdance

Concrete Kingdom

Paper Boats

Neon Rainfall

Cathedral of Snow

Dial Tone Blues

Palm Street Carnival

Riot in Aisle Nine

Sunset Overpass


Top recommendations:

Night Drive Loop - Score: 0.71
Because: energy close (0.75 vs 0.70), mood matches (moody)

Gym Hero - Score: 0.64
Because: valence close (0.77 vs 0.77), acousticness close (0.05 vs 0.01), tempo close (132 vs 139 bpm)

Neon Rainfall - Score: 0.62
Because: valence close (0.74 vs 0.77), acousticness close (0.06 vs 0.01), tempo close (128 vs 139 bpm)

Rooftop Lights - Score: 0.61
Because: energy close (0.76 vs 0.70), valence close (0.81 vs 0.77), tempo close (124 vs 139 bpm)

Sunrise City - Score: 0.61
Because: energy close (0.82 vs 0.70), valence close (0.84 vs 0.77)
```

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or demo video link here -->

---

## Example Profile Output

```
=== Rock fan — top recommendations ===

Storm Runner - Score: 0.99
Because: energy close (0.91 vs 0.90), valence close (0.48 vs 0.45), acousticness close (0.10 vs 0.10), tempo close (152 vs 150 bpm), genre matches (rock), mood matches (intense)

Gym Hero - Score: 0.75
Because: energy close (0.93 vs 0.90), acousticness close (0.05 vs 0.10), mood matches (intense)

Riot in Aisle Nine - Score: 0.65
Because: energy close (0.96 vs 0.90), valence close (0.40 vs 0.45), acousticness close (0.07 vs 0.10)

Neon Rainfall - Score: 0.60
Because: energy close (0.95 vs 0.90), acousticness close (0.06 vs 0.10)

Empire of Dust - Score: 0.60
Because: energy close (0.97 vs 0.90), acousticness close (0.03 vs 0.10)


=== Pop fan — top recommendations ===

Sunrise City - Score: 0.99
Because: energy close (0.82 vs 0.80), valence close (0.84 vs 0.85), acousticness close (0.18 vs 0.15), tempo close (118 vs 120 bpm), genre matches (pop), mood matches (happy)

Rooftop Lights - Score: 0.80
Because: energy close (0.76 vs 0.80), valence close (0.81 vs 0.85), tempo close (124 vs 120 bpm), mood matches (happy)

Palm Street Carnival - Score: 0.79
Because: energy close (0.84 vs 0.80), valence close (0.88 vs 0.85), acousticness close (0.28 vs 0.15), mood matches (happy)

Gym Hero - Score: 0.78
Because: energy close (0.93 vs 0.80), valence close (0.77 vs 0.85), acousticness close (0.05 vs 0.15), tempo close (132 vs 120 bpm), genre matches (pop)

Neon Rainfall - Score: 0.62
Because: energy close (0.95 vs 0.80), valence close (0.74 vs 0.85), acousticness close (0.06 vs 0.15), tempo close (128 vs 120 bpm)


=== Jazz fan — top recommendations ===

Coffee Shop Stories - Score: 0.99
Because: energy close (0.37 vs 0.38), valence close (0.71 vs 0.70), acousticness close (0.89 vs 0.88), tempo close (90 vs 90 bpm), genre matches (jazz), mood matches (relaxed)

Library Rain - Score: 0.65
Because: energy close (0.35 vs 0.38), valence close (0.60 vs 0.70), acousticness close (0.86 vs 0.88)

Focus Flow - Score: 0.65
Because: energy close (0.40 vs 0.38), valence close (0.59 vs 0.70), acousticness close (0.78 vs 0.88), tempo close (80 vs 90 bpm)

Paper Boats - Score: 0.63
Because: energy close (0.33 vs 0.38), acousticness close (0.82 vs 0.88), tempo close (104 vs 90 bpm)

Spacewalk Thoughts - Score: 0.63
Because: energy close (0.28 vs 0.38), valence close (0.65 vs 0.70), acousticness close (0.92 vs 0.88)
```

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this



