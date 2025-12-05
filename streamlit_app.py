# streamlit_app.py
import streamlit as st
import sqlite3
from datetime import datetime
import pandas as pd
import random
import pathlib

# ---------- CONFIG ----------
DB_PATH = pathlib.Path("flashcards.db")
st.set_page_config(page_title="BrightFlash — Quiz & Flashcards", layout="wide",
                   initial_sidebar_state="expanded")

# ---------- STYLES (bright + colorful) ----------
st.markdown(
    """
    <style>
    /* page background */
    .stApp {
      background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 50%, #ff8fab 100%);
      color: #222;
    }
    /* card like panels */
    .panel {
      background: rgba(255,255,255,0.9);
      padding: 16px;
      border-radius: 12px;
      box-shadow: 0 6px 18px rgba(0,0,0,0.08);
    }
    .big-btn {
      background: linear-gradient(90deg,#7ee8fa,#80ff72);
      border:none;
      padding:10px 18px;
      border-radius:10px;
      font-weight:600;
    }
    .accent {
      color: #ff3d81;
      font-weight:700;
    }
    .muted { color:#555; }
    </style>
    """,
    unsafe_allow_html=True
)

# ---------- DB HELPERS ----------
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS decks (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        description TEXT,
        created_at TEXT NOT NULL
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS cards (
        id INTEGER PRIMARY KEY,
        deck_id INTEGER NOT NULL,
        question TEXT NOT NULL,
        answer TEXT NOT NULL,
        created_at TEXT NOT NULL,
        ease REAL DEFAULT 2.5,
        interval INTEGER DEFAULT 0,
        reps INTEGER DEFAULT 0,
        FOREIGN KEY(deck_id) REFERENCES decks(id) ON DELETE CASCADE
    )
    """)
    conn.commit()
    conn.close()

def create_deck(title, description):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO decks (title, description, created_at) VALUES (?, ?, ?)",
                (title, description, datetime.utcnow().isoformat()))
    conn.commit()
    deck_id = cur.lastrowid
    conn.close()
    return deck_id

def list_decks():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM decks ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows

def get_deck(deck_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM decks WHERE id = ?", (deck_id,))
    row = cur.fetchone()
    conn.close()
    return row

def delete_deck(deck_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM decks WHERE id = ?", (deck_id,))
    conn.commit()
    conn.close()

def add_card(deck_id, q, a):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO cards (deck_id, question, answer, created_at) VALUES (?, ?, ?, ?)",
                (deck_id, q, a, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

def list_cards(deck_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM cards WHERE deck_id = ? ORDER BY id", (deck_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

def get_card(card_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM cards WHERE id = ?", (card_id,))
    row = cur.fetchone()
    conn.close()
    return row

# ---------- INIT ----------
init_db()

# ---------- UI LAYOUT ----------
st.title("🎉 BrightFlash — Quiz & Flashcards")

# Sidebar: create / choose deck
with st.sidebar:
    st.markdown("<div class='panel'>", unsafe_allow_html=True)
    st.header("Decks")
    # create deck form
    with st.form("create_deck_form", clear_on_submit=True):
        new_title = st.text_input("New deck title", placeholder="e.g. Python Basics")
        new_desc = st.text_area("Description (optional)", height=60)
        create_btn = st.form_submit_button("Create deck", help="Create a new deck")
        if create_btn:
            if not new_title.strip():
                st.error("Deck title is required.")
            else:
                create_deck(new_title.strip(), new_desc.strip())
                st.success("Deck created!")
                st.rerun()

    st.write("---")
    decks = list_decks()
    if not decks:
        st.info("No decks yet — create one above. ✨")
    else:
        deck_options = {f"{d['id']} — {d['title']}": d["id"] for d in decks}
        selected_label = st.selectbox("Choose deck", options=list(deck_options.keys()))
        selected_deck_id = deck_options[selected_label]
        st.write(f"Selected: **{get_deck(selected_deck_id)['title']}**")
        if st.button("Delete this deck", key="del_deck"):
            delete_deck(selected_deck_id)
            st.success("Deck deleted.")
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# Main columns
col1, col2 = st.columns([2, 3])

# Left column: deck editor + cards list
with col1:
    st.markdown("<div class='panel'>", unsafe_allow_html=True)
    st.subheader("Deck Editor")
    if 'selected_deck_id' not in st.session_state:
        st.session_state.selected_deck_id = locals().get('selected_deck_id', None)
    # ensure selected deck tracked across interactions
    st.session_state.selected_deck_id = locals().get('selected_deck_id', st.session_state.get('selected_deck_id'))

    if not decks:
        st.info("Create a deck in the sidebar to start adding cards.")
    else:
        deck_id = selected_deck_id if 'selected_deck_id' in locals() else st.session_state.get('selected_deck_id')
        st.session_state.selected_deck_id = deck_id

        deck = get_deck(deck_id)
        st.markdown(f"## <span class='accent'>{deck['title']}</span>", unsafe_allow_html=True)
        if deck['description']:
            st.write(deck['description'])
        st.write("")  # spacer

        # add new card
        with st.form("add_card_form", clear_on_submit=True):
            q = st.text_area("Question", height=80, placeholder="Type the question...")
            a = st.text_area("Answer", height=80, placeholder="Type the answer...")
            add_btn = st.form_submit_button("Add card")
            if add_btn:
                if not q.strip() or not a.strip():
                    st.error("Both question and answer required.")
                else:
                    add_card(deck_id, q.strip(), a.strip())
                    st.success("Card added!")
                    st.rerun()

        st.write("---")
        st.subheader("Cards")
        cards = list_cards(deck_id)
        if not cards:
            st.info("No cards in this deck yet.")
        else:
            # show as dataframe with small preview
            df = pd.DataFrame([{"id": c["id"], "question": (c["question"][:80] + ("..." if len(c["question"])>80 else "")),
                                "answer": (c["answer"][:80] + ("..." if len(c["answer"])>80 else ""))}
                               for c in cards])
            st.table(df)

    st.markdown("</div>", unsafe_allow_html=True)

# Right column: study mode
with col2:
    st.markdown("<div class='panel'>", unsafe_allow_html=True)
    st.subheader("Study Mode ⚡")
    if not decks:
        st.info("Add a deck to begin studying.")
    else:
        deck_id = st.session_state.get('selected_deck_id', selected_deck_id)
        cards = list_cards(deck_id)
        if not cards:
            st.warning("This deck has no cards. Add cards to study.")
        else:
            # study controls
            study_order = st.selectbox("Study order", ["Random", "Sequential"])
            show_answer_on_click = st.checkbox("Reveal answer automatically when asked", value=False)

            # pick next card
            if "study_index" not in st.session_state:
                st.session_state.study_index = 0
                st.session_state.history = []
                st.session_state.correct = 0
                st.session_state.total = 0

            if st.button("Reset session"):
                st.session_state.study_index = 0
                st.session_state.history = []
                st.session_state.correct = 0
                st.session_state.total = 0

            # select a card
            if study_order == "Random":
                card = random.choice(cards)
            else:
                idx = st.session_state.study_index % len(cards)
                card = cards[idx]

            st.markdown(f"### Q: {card['question']}")
            if show_answer_on_click:
                st.markdown(f"**A:** {card['answer']}")
            else:
                if st.button("Reveal answer"):
                    st.markdown(f"**A:** {card['answer']}")

            # scoring
            col_good, col_bad, col_next = st.columns([1,1,2])
            with col_good:
                if st.button("I knew it ✅"):
                    st.session_state.correct = st.session_state.get('correct', 0) + 1
                    st.session_state.total = st.session_state.get('total', 0) + 1
                    st.session_state.history.append((card['id'], True))
                    st.session_state.study_index += 1
            with col_bad:
                if st.button("I missed it ❌"):
                    st.session_state.total = st.session_state.get('total', 0) + 1
                    st.session_state.history.append((card['id'], False))
                    st.session_state.study_index += 1
            with col_next:
                if st.button("Next (skip)"):
                    st.session_state.study_index += 1

            # stats
            st.write("---")
            total = st.session_state.get('total', 0)
            correct = st.session_state.get('correct', 0)
            acc = f"{(correct/total*100):.0f}%" if total>0 else "—"
            st.metric(label="Progress", value=f"{correct}/{total}", delta=acc)

            # recent history list
            st.subheader("Recent answers")
            hist = st.session_state.get('history', [])
            if not hist:
                st.write("No answers yet — start studying!")
            else:
                rows = []
                for cid, ok in hist[-10:][::-1]:
                    c = get_card(cid)
                    rows.append({"Q": c["question"][:60]+"..." if len(c["question"])>60 else c["question"],
                                 "Result": "✅" if ok else "❌"})
                st.table(pd.DataFrame(rows))

    st.markdown("</div>", unsafe_allow_html=True)

# ---------- Footer ----------
st.markdown("<div style='margin-top:18px; text-align:center;</div>",
            unsafe_allow_html=True)

