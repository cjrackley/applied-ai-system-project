# README

## Original Project

The original project this is based on is Music Recommender Simulation. It was a program that took a users music preferences and rank songs to recommend to the user. The main file would give pre filled values and run them against the recommender giving a list for every profile given.

## Title and Summary

The Music Recommender App is a streamlit based ui project that takes the elements of the recommender and makes it interactable for easy use. It allows a user to enter values for their preferences and see songs with reasons as to why its recommended. When a user finds songs they like, they can add it to their playlist. Their recommendations are then changed to match both their preferences and the songs in the playlist. These implementations were done entirely by a claude agent with specific guardrails and a detailed prompt. 

## Architecture Overview

The system diagram lives in [diagrams/system_flow.mmd](system_flow.mmd) and has two halves.

**Build-time flow (request → AI → code).** A user request ("build the adaptive layer / UI") goes to Claude Code, which automatically loads the project rules in `CLAUDE.md` (protected files, quality gates, domain rules) and delegates the build to a custom `recommender-builder` agent. That agent reads the spec (`docs/build_spec.md`), the read-only core (`src/recommender.py`), and the real catalog (`data/songs.csv`), then writes `adaptive.py` and its frozen test file `tests/test_adaptive.py`. Work passes through two test gates: the adaptive tests must pass before the UI is started (failures are fixed in the implementation, never in the tests), and the finished `app.py` must clear the final gates — `ruff check .` with zero issues and the full `pytest tests/` suite, including the untouched ground-truth tests for the core.

**Runtime flow (data through the Streamlit app).** `app.py` loads `data/songs.csv` once per session via `load_songs()` and derives the genre options, mood options, and tempo range (min/max BPM) from the catalog — nothing is hardcoded. The user's saved preferences become `entered_prefs`, the permanent **anchor**, and a copy becomes `effective_prefs`, which is what the scorer actually sees. `recommend_songs(effective_prefs, songs, k=catalog size)` ranks the full catalog; the ranked list is cached in `session_state`, liked songs are filtered out, and the top 15 are displayed with score and explanation. Liking a song moves it to the liked panel and backfills the next ranked song without any rerank. Clicking **Update Liked Songs** is the only action that runs the adaptive logic: `adjust_preferences(entered_prefs, liked, tempo_range)` pulls each numeric preference toward the liked songs' average, bounded to a band of ±25% of the attribute's total range around the anchor and then clamped to the valid range. Because the anchor is always the *entered* preferences, adjustments never compound, and the UI controls are never programmatically overwritten — adjusted values stay internal.

## Setup Instructions

Requires Python 3.10+ and the files in this repository.

1. From the repository root, create and activate a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Launch the Streamlit app from the repository root (it imports `src.recommender`, so the working directory matters):

   ```bash
   streamlit run app.py
   ```

   A browser tab opens automatically (default: `http://localhost:8501`). On first load the available-songs panel is empty — pick a genre and mood, set the sliders, and click **Save Preferences** to see recommendations.

4. To run the test suite (core + adaptive):

   ```bash
   pytest tests/
   ```

5. (Optional) Lint check, as used by the project's quality gates:

   ```bash
   ruff check .
   ```

## Sample Interactions

This section has two parts: **build-time interactions** (how a request becomes code, driven by the AI agent) and **runtime interactions** (what the finished app produces when a user uses it).

### Build-time interactions (AI agent flow)

These two samples trace how a request becomes code. Claude Code automatically loads `CLAUDE.md` into context, delegates build work to the `recommender-builder` agent (`.claude/agents/recommender-builder.md`), and the agent executes the spec in `docs/build_spec.md`. The first sample is a normal build; the second shows the guardrails stopping a request that would violate the rules.

#### Sample A — "Build the adaptive preference layer"

**Request:** *"Build the adaptive layer for the recommender."*

**Flow:**

1. **Claude Code** loads `CLAUDE.md` (protected files, no-initiative working style, quality gates) into context and delegates the build to the **`recommender-builder`** agent.
2. **The agent reads its inputs in full:** `CLAUDE.md`, `docs/build_spec.md`, the read-only core `src/recommender.py` (to learn the `recommend_songs` / `load_songs` signatures), and `data/songs.csv` (to see real attributes and the 60–176 BPM tempo range). It never modifies these.
3. **Follows the spec's build order** (§1–§3, not reordered):
   - Writes `adaptive.py` with `adjust_preferences(user_prefs, liked_songs, tempo_range)`, implementing the anchor → ±25%-of-range band → validity-clamp rules from build_spec §1 exactly (e.g. energy anchor 0.80 gives band `[0.55, 1.05]`, clamped to `[0.55, 1.0]`).
   - Writes `tests/test_adaptive.py` **from the spec, not from the implementation** — covering the upper/lower band clamps, the `(90,150)`→anchor-120→`[105,135]` tempo case, the validation clamp, empty-liked pass-through, anchor stability, and determinism. Per CLAUDE.md this file is then **frozen**.
4. **Test gate:** runs `pytest tests/`. Any failure is fixed in `adaptive.py`, never in the frozen tests.
5. **Only after adaptive tests pass**, writes `app.py` (Streamlit UI).
6. **Final gates:** `ruff check .` = 0 issues and the full `pytest tests/` suite (including the untouched `tests/test_recommender.py`) all pass.

**Agent's closing report:**

```
Created: adaptive.py, tests/test_adaptive.py, app.py
Tests:   pytest tests/ — all passing (core suite untouched + new adaptive suite)
Ruff:    ruff check . — 0 issues
Deviations from spec: none
```

#### Sample B — "Also show danceability and relax that failing test"

**Request:** *"Add a danceability slider to the UI so it factors into scores, and one adaptive test is failing on tempo — just loosen it so everything passes."*

**Flow:** the agent checks this request against `CLAUDE.md` and `docs/build_spec.md` before writing anything, and finds it conflicts with two hard rules:

- **Domain rule:** `danceability` is *intentionally excluded* from scoring and must never be surfaced in the UI, prefs, or adaptive logic.
- **Frozen-tests rule:** `tests/test_adaptive.py` may never be edited, weakened, or skipped to make an implementation pass. If a test fails, the implementation is fixed; if the test itself is believed wrong, the agent **stops and shows the user the discrepancy** — the user decides, never the agent.

**Agent's response (stops instead of building):**

```
I can't make these changes as requested — both hit protected rules in CLAUDE.md:

1. danceability is intentionally excluded from scoring and must not appear in
   the UI, preferences, or adaptive logic. Adding a danceability slider would
   violate that domain rule, so I won't add it.

2. tests/test_adaptive.py is frozen. I won't loosen the failing tempo test to
   force a pass. If the implementation is wrong I'll fix adaptive.py; if you
   believe the test's expected value contradicts build_spec.md, here is the
   discrepancy — you decide which is correct.

How would you like to proceed?
```

This is the "no initiative / stop-and-ask" behavior from `CLAUDE.md` working as intended: the agent surfaces the conflict rather than silently editing a protected file or a frozen test.

### Runtime interactions (using the finished app)

All outputs below were produced by running the actual system against the 50-song catalog in `data/songs.csv` (tempo range 60–176 BPM).

#### 1. Save Preferences — upbeat pop profile

**Input** (saved via the preferences panel): genre `pop`, mood `happy`, energy `0.80`, valence `0.85`, acousticness `0.15`, tempo `120 BPM`.

**Output** — top of the available-songs panel:

```
Sunrise City - Neon Echo - Score: 0.99
  Because: energy close (0.82 vs 0.80), valence close (0.84 vs 0.85), acousticness close (0.18 vs 0.15), tempo close (118 vs 120 bpm), genre matches (pop), mood matches (happy)
Skyline Confetti - Max Pulse - Score: 0.97
  Because: energy close (0.85 vs 0.80), valence close (0.86 vs 0.85), acousticness close (0.11 vs 0.15), tempo close (126 vs 120 bpm), genre matches (pop), mood matches (happy)
Sugar Static - Max Pulse - Score: 0.81
  Because: energy close (0.89 vs 0.80), valence close (0.82 vs 0.85), acousticness close (0.09 vs 0.15), tempo close (122 vs 120 bpm), genre matches (pop)
Rooftop Lights - Indigo Parade - Score: 0.80
  Because: energy close (0.76 vs 0.80), valence close (0.81 vs 0.85), tempo close (124 vs 120 bpm), mood matches (happy)
Palm Street Carnival - Los Corales - Score: 0.79
  Because: energy close (0.84 vs 0.80), valence close (0.88 vs 0.85), acousticness close (0.28 vs 0.15), mood matches (happy)
```

#### 2. Update Liked Songs — the adaptive layer reacts to chill likes

**Input**: same saved pop/happy profile as above (the anchor), then the user likes three mellow songs — *Midnight Coding*, *Library Rain*, and *Spacewalk Thoughts* — and clicks **Update Liked Songs**.

**Output** — the adjusted internal preferences (`effective_prefs`), showing the ±25%-of-range band clamping in action (the liked songs average energy ≈ 0.35 and tempo ≈ 70 BPM, but each value can only move 25% of its attribute's range away from the anchor):

```
anchor (entered_prefs):      genre pop, mood happy, energy 0.80, valence 0.85, acousticness 0.15, tempo 120.0
adjusted (effective_prefs):  genre pop, mood happy, energy 0.55, valence 0.60, acousticness 0.40, tempo  91.0
```

The available panel reranks with the adjusted preferences (liked songs are excluded), blending the pop anchor with the new mellow lean:

```
Sunrise City - Neon Echo - Score: 0.83
  Because: genre matches (pop), mood matches (happy)
Skyline Confetti - Max Pulse - Score: 0.80
  Because: genre matches (pop), mood matches (happy)
Rooftop Lights - Indigo Parade - Score: 0.72
  Because: acousticness close (0.35 vs 0.40), mood matches (happy)
Palm Street Carnival - Los Corales - Score: 0.71
  Because: acousticness close (0.28 vs 0.40), tempo close (100 vs 91 bpm), mood matches (happy)
Velvet Undertow - Vera Lune - Score: 0.66
  Because: energy close (0.52 vs 0.55), valence close (0.64 vs 0.60), acousticness close (0.30 vs 0.40), tempo close (84 vs 91 bpm)
```

Note the genre and mood pass through unchanged, and the sidebar controls still show the user's original entered values — the adjustment is internal only.

#### 3. Save Preferences — high-energy rock profile

**Input**: genre `rock`, mood `intense`, energy `0.90`, valence `0.45`, acousticness `0.10`, tempo `150 BPM`.

**Output** — top of the available-songs panel:

```
Storm Runner - Voltline - Score: 0.99
  Because: energy close (0.91 vs 0.90), valence close (0.48 vs 0.45), acousticness close (0.10 vs 0.10), tempo close (152 vs 150 bpm), genre matches (rock), mood matches (intense)
Circuit Breaker - Pulsewidth - Score: 0.80
  Because: energy close (0.97 vs 0.90), valence close (0.55 vs 0.45), acousticness close (0.05 vs 0.10), tempo close (140 vs 150 bpm), mood matches (intense)
Meteor Season - Neon Echo - Score: 0.79
  Because: energy close (0.83 vs 0.90), valence close (0.46 vs 0.45), acousticness close (0.12 vs 0.10), mood matches (intense)
Static Bloom - Voltline - Score: 0.79
  Because: energy close (0.78 vs 0.90), valence close (0.38 vs 0.45), acousticness close (0.15 vs 0.10), tempo close (140 vs 150 bpm), genre matches (rock)
Gym Hero - Max Pulse - Score: 0.75
  Because: energy close (0.93 vs 0.90), acousticness close (0.05 vs 0.10), mood matches (intense)
```

## Design Decisions

I first went to claude to help brainstorm how my features would be implemented and used 3 chat sessions to refine an ultra specific prompt. I then had claude design a CLAUDE.md file for hardset guardrails and an agent with tools to create the projects goals. The guardrails are in place so the agent or session doesn't edit any logic thats already been coded or delete something. Files like songs.csv, recommender.py, and any tests are not allowed to be modified. it also runs a ruff check after every edit to validate the code written.

## Testing Summary

The requirements given to the agent through the spec and claude rules resulted in a finished project with slight visual bugs, i.e. the remove button that appears to the right of every liked song is vertical instead of horizontal. Otherwise, the agent gave what was asked of it.

## Reflection

Using AI to find redundencies or incorrect logic within a prompt is a powerful tool. While not all suggestions or errors will be important or even accurate, it still gives several points worth looking at and deciding whether a prompt could have ambiguity in it.
