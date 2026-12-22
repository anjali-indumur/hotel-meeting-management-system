# Hotel Meeting Management System

A Python + Streamlit hotel meeting-room booking application using SQLite, with Ngrok support for temporary public access.

## Important: VS Code and GitHub
Python source files (`.py`) are standard text/code files. They are not PyCharm files. Open this folder in Visual Studio Code using `OPEN_IN_VSCODE.code-workspace`, or use **File → Open Folder**. GitHub stores the code files; it does not execute them. Run the app locally using the instructions below.

## Features
- List meeting rooms, capacity, hourly rate and amenities
- Create meeting-room bookings
- Validate customer details, booking dates, times and capacity
- Prevent overlapping confirmed bookings
- View and cancel bookings by email
- Password-protected admin dashboard
- SQLite database created automatically
- Optional Ngrok public URL

## Files
- `app.py` — Streamlit application
- `database.py` — SQLite database and booking logic
- `run_ngrok.py` — launches Streamlit through Ngrok
- `test_database.py` — automated tests
- `RUN_APP.bat` — Windows double-click launcher for the app
- `RUN_TESTS.bat` — Windows double-click test runner
- `OPEN_IN_VSCODE.code-workspace` — opens the project in VS Code
- `requirements.txt` / `requirements-dev.txt` — dependencies
- `ARCHITECTURE.md` — architecture notes
- `rooms.png` / `booking.png` — project screenshots

## Run in VS Code on Windows
1. Install Python 3.10+ and Visual Studio Code.
2. In VS Code, install the Microsoft **Python** extension.
3. Extract this ZIP.
4. Double-click `OPEN_IN_VSCODE.code-workspace` (if Windows associates it with VS Code), or open VS Code and choose **File → Open Folder**.
5. Open **Terminal → New Terminal**, then run:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   py -m pip install -r requirements.txt
   py -m streamlit run app.py
   ```

The app normally opens at `http://localhost:8501`. Alternatively, double-click `RUN_APP.bat`.

## Run tests
Run:

```powershell
py -m pip install -r requirements-dev.txt
py -m pytest -q test_database.py
```

Or double-click `RUN_TESTS.bat`.

## Admin password
Set an admin password in the terminal before starting Streamlit:

```powershell
$env:ADMIN_PASSWORD="choose-a-strong-password"
```

Do not commit real passwords or tokens.

## Ngrok public access
1. Create an Ngrok account and obtain an auth token.
2. Set it in PowerShell for the current session:

   ```powershell
   $env:NGROK_AUTHTOKEN="YOUR_NGROK_TOKEN"
   ```
3. Run:

   ```powershell
   py run_ngrok.py
   ```

The public URL is temporary and works only while the app and tunnel are running. Never put the real token in GitHub.

## Screenshots
![Rooms screen](rooms.png)

![Booking screen](booking.png)

## Notes
This is a sample project implementation based on the supplied project description, not verified original internship source code. Review and understand the code before representing it as your own work.
