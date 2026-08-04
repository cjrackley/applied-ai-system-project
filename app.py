"""Streamlit UI for the music recommender.

Implements the UI described in docs/build_spec.md:
- Preferences panel with two preference states (entered_prefs / effective_prefs).
- Available songs panel: always the top 15 non-liked songs from the cached
  ranked list.
- Liked/saved songs panel (the playlist) with remove controls.
- "Save Preferences" and "Update Liked Songs" are the ONLY actions that
  recompute rankings; "Update Liked Songs" is the only one that runs the
  adaptive logic.
"""

from pathlib import Path

import streamlit as st

from adaptive import adjust_preferences
from src.recommender import load_songs, recommend_songs

DATA_PATH = Path(__file__).parent / "data" / "songs.csv"
DISPLAY_COUNT = 15


def init_state() -> None:
    """One-time session_state setup: catalog, derived options, app state."""
    if "songs" in st.session_state:
        return
    songs = load_songs(str(DATA_PATH))
    st.session_state.songs = songs
    tempos = [s["tempo_bpm"] for s in songs]
    st.session_state.tempo_range = (min(tempos), max(tempos))
    st.session_state.genre_options = sorted({s["genre"] for s in songs})
    st.session_state.mood_options = sorted({s["mood"] for s in songs})
    st.session_state.entered_prefs = None
    st.session_state.effective_prefs = None
    st.session_state.ranked = None  # cached ranked list of (song, score, expl)
    st.session_state.liked = []  # liked == saved == the playlist


def like_song(song: dict) -> None:
    """Move a song into the liked panel. No recompute, no rerank."""
    liked_ids = {s["id"] for s in st.session_state.liked}
    if song["id"] not in liked_ids:
        st.session_state.liked.append(song)


def remove_liked_song(song_id: int) -> None:
    """Remove a song from the playlist. No preference recomputation."""
    st.session_state.liked = [
        s for s in st.session_state.liked if s["id"] != song_id
    ]


def save_preferences() -> None:
    """Set the anchor from the current controls and recompute rankings."""
    genre = st.session_state.genre_control
    mood = st.session_state.mood_control
    if genre is None or mood is None:
        st.session_state.save_error = "Genre and mood are required fields."
        return
    st.session_state.save_error = None
    prefs = {
        "genre": genre,
        "mood": mood,
        "energy": st.session_state.energy_control,
        "valence": st.session_state.valence_control,
        "acousticness": st.session_state.acousticness_control,
        "tempo_bpm": st.session_state.tempo_control,
    }
    st.session_state.entered_prefs = prefs
    # Reset effective_prefs to the anchor, discarding any prior adjustment.
    st.session_state.effective_prefs = dict(prefs)
    st.session_state.ranked = recommend_songs(
        st.session_state.effective_prefs,
        st.session_state.songs,
        k=len(st.session_state.songs),
    )


def update_liked_songs() -> None:
    """Run the adaptive logic against the anchor and rerank."""
    if st.session_state.entered_prefs is None:
        return
    st.session_state.effective_prefs = adjust_preferences(
        st.session_state.entered_prefs,
        st.session_state.liked,
        st.session_state.tempo_range,
    )
    st.session_state.ranked = recommend_songs(
        st.session_state.effective_prefs,
        st.session_state.songs,
        k=len(st.session_state.songs),
    )


def render_preferences_panel() -> None:
    st.sidebar.header("Preferences")
    st.sidebar.selectbox(
        "Genre",
        st.session_state.genre_options,
        index=None,
        placeholder="Select preference",
        key="genre_control",
    )
    st.sidebar.selectbox(
        "Mood",
        st.session_state.mood_options,
        index=None,
        placeholder="Select preference",
        key="mood_control",
    )
    st.sidebar.slider("Energy", 0.0, 1.0, key="energy_control")
    st.sidebar.slider("Valence", 0.0, 1.0, key="valence_control")
    st.sidebar.slider("Acousticness", 0.0, 1.0, key="acousticness_control")
    tempo_lo, tempo_hi = st.session_state.tempo_range
    st.sidebar.slider(
        "Tempo (BPM)", tempo_lo, tempo_hi, key="tempo_control"
    )
    st.sidebar.button("Save Preferences", on_click=save_preferences)
    if st.session_state.get("save_error"):
        st.sidebar.error(st.session_state.save_error)


def render_available_panel() -> None:
    st.subheader("Available songs")
    if st.session_state.ranked is None:
        st.info("Fill in and save your preferences to see recommendations.")
        return
    liked_ids = {s["id"] for s in st.session_state.liked}
    display = [
        entry
        for entry in st.session_state.ranked
        if entry[0]["id"] not in liked_ids
    ][:DISPLAY_COUNT]
    for song, score, explanation in display:
        info_col, like_col = st.columns([6, 1])
        with info_col:
            st.markdown(f"**{song['title']}** — {song['artist']}")
            st.caption(f"Score: {score:.2f} · {explanation}")
        with like_col:
            st.button(
                "❤️",
                key=f"like_{song['id']}",
                on_click=like_song,
                args=(song,),
            )


def render_liked_panel() -> None:
    st.subheader("Liked songs")
    if not st.session_state.liked:
        st.caption("No liked songs yet.")
    for song in st.session_state.liked:
        info_col, remove_col = st.columns([6, 1])
        with info_col:
            st.markdown(f"**{song['title']}** — {song['artist']}")
        with remove_col:
            st.button(
                "Remove",
                key=f"remove_{song['id']}",
                on_click=remove_liked_song,
                args=(song["id"],),
            )
    st.button(
        "Update Liked Songs",
        on_click=update_liked_songs,
        disabled=st.session_state.entered_prefs is None,
    )


def main() -> None:
    init_state()
    st.title("Music Recommender")
    render_preferences_panel()
    available_col, liked_col = st.columns([3, 2])
    with available_col:
        render_available_panel()
    with liked_col:
        render_liked_panel()


main()
