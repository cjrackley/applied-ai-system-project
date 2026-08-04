# Task: Add a Streamlit UI + adaptive preference layer to my music recommender

## Context
This project is a small music recommender. The working core lives in `recommender.py`
and must NOT be modified — it has a passing test suite (`tests/test_recommender.py`) that
is the ground truth. The key function you'll build on is:

    recommend_songs(user_prefs: dict, songs: list[dict], k: int) -> list[(song_dict, score, explanation)]

Song attributes: id, title, artist, genre, mood, energy, tempo_bpm, valence,
danceability, acousticness. The scorer uses genre, mood, energy, valence, tempo_bpm,
and acousticness. danceability is intentionally excluded — do not surface it anywhere.

## Two preference states (core concept — structure session_state around this)
- `entered_prefs`: the values the user set via the UI controls. These are NEVER
  modified automatically. They only change when the user changes a control and
  clicks "Save Preferences".
- `effective_prefs`: the preferences actually passed to recommend_songs. Initially
  equal to entered_prefs; updated by the adaptive logic (see below).
- Controls are NEVER programmatically overwritten. They retain whatever the
  user last physically set them to, even if those edits are unsaved. In
  particular, the adaptive logic's adjusted values are internal only and must
  never appear in the controls. (A user mid-edit — e.g., slider moved but
  "Save Preferences" not yet clicked — keeps their in-progress value across
  Streamlit reruns; do not snap controls back to entered_prefs.)

## What to build (in this order)

### 1. `adaptive.py` — pure preference-adjustment logic (build + test this FIRST)
Implement one pure function:

    adjust_preferences(user_prefs: dict, liked_songs: list[dict],
                       tempo_range: tuple[float, float]) -> dict

`user_prefs` here is always the ANCHOR: the user's entered preferences
(entered_prefs), never a previously adjusted result. `tempo_range` is the
catalog's (min BPM, max BPM), passed in by the caller.

Rules:
- Only numeric prefs are adjusted: energy, valence, tempo_bpm, acousticness.
- genre and mood pass through UNCHANGED.
- Band rule — the adjustment band is ±25% OF THE ATTRIBUTE'S TOTAL RANGE,
  applied as an absolute offset around the anchor:
  - energy, valence, acousticness: range is [0.0, 1.0], width 1.0, so the band
    is anchor ± 0.25. Example: anchor 0.67 -> band [0.42, 0.92].
  - tempo_bpm: range is the catalog's [min BPM, max BPM]. Example: if the
    catalog spans 90–150 BPM, width is 60, so the band is anchor ± 15.
    Anchor 120 -> band [105, 135].
- For each numeric pref:
    1. liked_avg = mean of that attribute across liked_songs
    2. adjusted  = clamp(liked_avg, anchor − band_offset, anchor + band_offset)
    3. VALIDATION: then clamp adjusted to the attribute's valid range so it can
       never fall outside it —
       - energy, valence, acousticness: [0.0, 1.0]
       - tempo_bpm: [catalog min BPM, catalog max BPM]
       This second clamp is required (e.g., anchor 0.9 gives a raw band of
       [0.65, 1.15]; the effective band must be [0.65, 1.0]).
- Empty liked_songs -> return user_prefs unchanged.
- Function must be PURE: no UI, no global state, no I/O.

Repeated calls across multiple saves always clamp against the ORIGINAL entered
values (the anchor), never against previously adjusted values. The anchor changes
only when the user re-saves their preferences.

### 2. `tests/test_adaptive.py` — frozen ground-truth tests for adaptive.py
Write these from THIS SPEC, not from the implementation's behavior. Once
written, this test file is FROZEN: you may not edit, weaken, skip, or delete
any test in it (or in `tests/test_recommender.py`) to make the implementation
pass. If a test fails, fix the implementation, never the test.

EXCEPTION: if you believe a test itself is wrong — it contradicts this spec or
contains a mistaken expected value — STOP and show me the discrepancy. Do not
silently edit either the test or the implementation to resolve the conflict;
I will decide which is correct.

Cover:
- Upper-bound clamp and lower-bound clamp of the ±0.25 band (0–1 attributes).
- Tempo band: with a (90, 150) tempo_range, anchor 120 clamps to [105, 135].
- Validation clamp: anchor 0.9 with liked_avg 1.0 -> result 1.0 (raw band top
  1.15 clamped to valid range); anchor 0.1 with liked_avg 0.0 -> result 0.0.
- Empty liked list returns prefs unchanged.
- Single liked song and multiple liked songs (verify averaging).
- genre and mood are untouched.
- Anchor stability: calling adjust_preferences twice with the same anchor but
  different liked lists never compounds — results are always relative to the anchor.
- Determinism: run adjust_preferences + recommend_songs N times on identical
  inputs and assert identical output every run.
All adaptive tests must pass before starting the UI.

### 3. `app.py` — Streamlit UI (build AFTER adaptive.py passes its tests)

**Streamlit execution model — read first.** Every widget interaction (button
click, slider change, selection) reruns the entire script. "Recompute" and
"rerank" below refer to *state changes*, not script reruns: the current ranked
list and the displayed available songs must be cached in `st.session_state`,
and a rerun must not recompute rankings or preferences unless the action that
triggered it explicitly calls for it (only the two Save/Update buttons do).
Liking a song will rerun the script like any interaction; on that rerun the app
serves the displayed list from session_state unchanged, applying only the
like's own effects (move song to liked panel, append backfill row).

Layout:

**Preferences panel**
- genre, mood -> select boxes, options derived from the DISTINCT values in the CSV
  (don't hardcode the lists — read them from the loaded catalog). Both start
  EMPTY with placeholder text "Select preference" (use `index=None` and the
  `placeholder` parameter) — no pre-selected default.
- energy, valence, acousticness -> sliders, range 0.0–1.0.
- tempo_bpm -> slider spanning the catalog's min/max BPM.
- **Startup state**: until the user completes their first "Save Preferences",
  the available songs panel shows no recommendations — display a message
  prompting the user to fill in and save their preferences.
- **"Save Preferences" button**: validates that genre and mood are both selected.
  If either is missing, show a "field required" message and do not proceed. On
  success: set entered_prefs (the anchor) from the current control values, reset
  effective_prefs to equal entered_prefs (discarding any prior adaptive
  adjustment), and recompute recommendations.
  NOTE: the liked list PERSISTS across preference re-saves; the next
  liked-songs update averages over the full persisted list.
- Changing a slider or select box does NOTHING until "Save Preferences" is
  clicked — no recompute, no rerank, no state change beyond the control's own
  (unsaved) value.

**Available songs panel**
- Always displays exactly 15 songs (fewer only if the catalog runs out of
  non-liked songs). Implementation: rank the FULL catalog with recommend_songs
  using effective_prefs (k = catalog size), store the ranked list in
  session_state, then filter out any song already in the liked list (this
  check is required — a song in the playlist must never appear in the
  available panel), and display the top 15 of what remains.
- Each row shows title, artist, score, explanation, and a ❤️ like button.
- Liking a song moves it out of this panel into the liked panel, and the next
  ranked non-liked song backfills so 15 remain displayed. Liking must NOT
  recompute preferences or rerank — the remaining songs keep their current
  order (served from the cached list in session_state); only the backfill row
  is appended.

**Liked/saved songs panel**
- Shows hearted songs. This list IS the playlist (liked == saved). It persists
  across saves and grows/shrinks as the user likes/removes songs.
- Each entry has a remove control. Removing a song makes it immediately eligible
  for the available panel again: it re-enters the displayed top-15 via the same
  rank-filter-top-15 logic (using the cached ranked list and the CURRENT
  effective_prefs). No preference recomputation occurs on removal.
- A song removed after influencing a prior update simply isn't in the average
  next time — the adjustment may move back toward the anchor. This is intended.

**"Update Liked Songs" button**
- On click: call adjust_preferences(entered_prefs, liked_songs, tempo_range) —
  anchor is always entered_prefs — store the result as effective_prefs,
  recompute recommendations with effective_prefs, and RERANK the available panel
  (re-rank by the new scores; this is not a random shuffle). Update the cached
  ranked list in session_state accordingly.
- This is the ONLY action besides "Save Preferences" that recomputes rankings,
  and the ONLY action that runs the adaptive logic.

**State & data**
- Use st.session_state for: liked list, entered_prefs, effective_prefs, and the
  current ranked list / displayed available songs. Single session only; no disk
  persistence.
- Load the catalog with the existing load_songs from recommender.py. Derive the
  tempo range (min/max BPM), genre options, and mood options from the loaded
  catalog.

## Constraints
- Do NOT modify recommender.py or tests/test_recommender.py.
- Once written, tests/test_adaptive.py is also frozen — never edit tests to
  make an implementation pass (see the EXCEPTION in section 2 for suspected
  test bugs: stop and ask).
- Create only: adaptive.py, app.py, tests/test_adaptive.py.
- After writing adaptive.py and app.py, run `ruff` (default configuration) over
  all new files and fix to zero errors/warnings.
- Run the FULL test suite (existing + new) and confirm everything passes before
  finishing.
- If any requirement here is ambiguous once you see the actual code/CSV, STOP and
  ask me before writing or changing files. Do not guess or add features I didn't
  request.

## Definition of done
- adaptive.py implements the anchor/band/validation logic exactly as specified.
- tests/test_adaptive.py passes, written from this spec and unmodified after
  writing.
- app.py runs a working Streamlit UI matching the spec, including the startup
  empty state, the two-button flow ("Save Preferences" vs. "Update Liked
  Songs"), the always-15 available panel, and the two preference states.
- ruff reports zero issues on the new files.
- Existing test_recommender.py still passes, untouched.