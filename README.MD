# BrightFlash — Quiz & Flashcards (Streamlit)

Simple colorful flashcards app built with Streamlit. Create decks, add cards, and study.

## Run locally
1. python -m venv .venv
2. source .venv/bin/activate  # or .venv\Scripts\activate on Windows
3. pip install -r requirements.txt
4. streamlit run streamlit_app.py

## Deploy
Push repository to GitHub and deploy to Streamlit Community Cloud (share.streamlit.io).

## Notes
- Uses a local SQLite `flashcards.db`. On Streamlit Community Cloud, the filesystem is ephemeral across container restarts.
- For persistence, consider Supabase or a hosted Postgres; contact me and I’ll wire it up.

Enjoy — make it bright! 🌟
