# Architecture

`app.py` provides the Streamlit user interface and calls `database.py` for SQLite persistence and booking validation. The database file (`hotel.db`) is created automatically at runtime. `run_ngrok.py` starts Streamlit and exposes its local port through Ngrok.
