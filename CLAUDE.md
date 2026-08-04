# Music Recommender — Project Rules

## About this project
A small-scale music recommender. Core scoring logic lives in `recommender.py`
and ranks songs from `data/songs.csv` against user preference profiles. A
Streamlit UI and adaptive preference layer are being added per the spec in
`docs/build_spec.md`.

## Protected files — NEVER modify
- `recommender.py` — the working core. Do not refactor, "improve", or touch it.
- `tests/test_recommender.py` — ground-truth suite for the core.
- `tests/test_adaptive.py` — once written, this file is also FROZEN. Never
  edit, weaken, skip, or delete a test to make an implementation pass. If a
  test fails, fix the implementation. If you believe a test itself is wrong
  (contradicts the spec), STOP and show the user the discrepancy — the user
  decides which is correct, never you.

## Working style — no initiative
- Never add features, files, refactors, or "improvements" the user did not
  explicitly request.
- If any requirement is ambiguous, STOP and ask before writing or changing
  any file. Do not guess.
- Ask before creating anything not named in the current task.

## Quality gates (required before declaring any task done)
- Run `ruff check .` (default configuration) on all new/modified files and fix
  to zero errors and warnings.
- Run the full test suite: `pytest tests/` — everything must pass, including
  the untouched existing tests.

## Key interfaces (do not change signatures)
- `recommend_songs(user_prefs: dict, songs: list[dict], k: int)`
  -> `list[(song_dict, score, explanation)]`
- `load_songs(csv_path: str) -> list[dict]`
- `adjust_preferences(user_prefs: dict, liked_songs: list[dict],
  tempo_range: tuple[float, float]) -> dict` (in `adaptive.py`)

## Domain rules that always apply
- `danceability` is intentionally excluded from scoring and must never be
  surfaced in UI, prefs, or adaptive logic.
- The adaptive anchor is always the user's ENTERED preferences, never a
  previously adjusted result. Adjustments never compound.
- UI controls are never programmatically overwritten; adjusted values are
  internal only.

## Data
- Catalog: `data/songs.csv`. Derive genre options, mood options, and the
  tempo range (min/max BPM) from this file at load time — never hardcode them.