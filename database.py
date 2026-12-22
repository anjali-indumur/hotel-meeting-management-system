"""SQLite storage and booking rules."""
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, time

DB_PATH = os.getenv("HOTEL_DB_PATH", "hotel.db")

DEFAULT_ROOMS = [
    ("Board Room", 10, 800.0, "TV screen, whiteboard, Wi-Fi"),
    ("Conference Hall", 50, 2500.0, "Projector, sound system, Wi-Fi"),
    ("Banquet Hall", 200, 6000.0, "Stage, sound system, catering area"),
]


@contextmanager
def connect(path=None):
    conn = sqlite3.connect(path or DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db(path=None):
    with connect(path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                capacity INTEGER NOT NULL CHECK (capacity > 0),
                rate_per_hour REAL NOT NULL CHECK (rate_per_hour >= 0),
                amenities TEXT NOT NULL DEFAULT ''
            );
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id INTEGER NOT NULL REFERENCES rooms(id),
                customer_name TEXT NOT NULL,
                email TEXT NOT NULL,
                booking_date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                attendees INTEGER NOT NULL,
                total_cost REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Confirmed'
            );
            """
        )
        if conn.execute("SELECT COUNT(*) FROM rooms").fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO rooms (name, capacity, rate_per_hour, amenities) "
                "VALUES (?, ?, ?, ?)",
                DEFAULT_ROOMS,
            )


def list_rooms(path=None):
    with connect(path) as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM rooms ORDER BY capacity")]


def add_room(name, capacity, rate, amenities="", path=None):
    name = name.strip()
    if not name:
        raise ValueError("Room name is required.")
    if capacity < 1 or rate < 0:
        raise ValueError("Capacity must be positive and rate cannot be negative.")
    try:
        with connect(path) as conn:
            conn.execute(
                "INSERT INTO rooms (name, capacity, rate_per_hour, amenities) "
                "VALUES (?, ?, ?, ?)",
                (name, capacity, rate, amenities.strip()),
            )
    except sqlite3.IntegrityError:
        raise ValueError("A room with this name already exists.")


def create_booking(room_id, customer_name, email, booking_date: date,
                   start: time, end: time, attendees: int, path=None):
    """Validate and save a booking. Returns (booking_id, total_cost)."""
    customer_name, email = customer_name.strip(), email.strip().lower()
    if not customer_name:
        raise ValueError("Name is required.")
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Enter a valid email address.")
    if booking_date < date.today():
        raise ValueError("Booking date cannot be in the past.")
    if end <= start:
        raise ValueError("End time must be after start time.")

    day, s, e = booking_date.isoformat(), start.strftime("%H:%M"), end.strftime("%H:%M")
    with connect(path) as conn:
        # Lock before checking so two users cannot take the same slot.
        conn.execute("BEGIN IMMEDIATE")
        room = conn.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
        if room is None:
            raise ValueError("Room not found.")
        if not 1 <= attendees <= room["capacity"]:
            raise ValueError(f"Attendees must be between 1 and {room['capacity']}.")
        clash = conn.execute(
            "SELECT 1 FROM bookings WHERE room_id = ? AND booking_date = ? "
            "AND status = 'Confirmed' AND start_time < ? AND end_time > ?",
            (room_id, day, e, s),
        ).fetchone()
        if clash:
            raise ValueError("This room is already booked for that time.")

        minutes = (end.hour * 60 + end.minute) - (start.hour * 60 + start.minute)
        cost = round(room["rate_per_hour"] * minutes / 60, 2)
        cur = conn.execute(
            "INSERT INTO bookings (room_id, customer_name, email, booking_date, "
            "start_time, end_time, attendees, total_cost) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (room_id, customer_name, email, day, s, e, attendees, cost),
        )
        return cur.lastrowid, cost


def list_bookings(email=None, path=None):
    query = ("SELECT b.id, r.name AS room, b.customer_name, b.email, b.booking_date, "
             "b.start_time, b.end_time, b.attendees, b.total_cost, b.status "
             "FROM bookings b JOIN rooms r ON r.id = b.room_id")
    params = ()
    if email is not None:
        query += " WHERE b.email = ?"
        params = (email.strip().lower(),)
    query += " ORDER BY b.booking_date, b.start_time"
    with connect(path) as conn:
        return [dict(r) for r in conn.execute(query, params)]


def cancel_booking(booking_id, email=None, path=None):
    """Cancel a confirmed booking. If email is given, it must match."""
    query = "UPDATE bookings SET status = 'Cancelled' WHERE id = ? AND status = 'Confirmed'"
    params = [booking_id]
    if email is not None:
        query += " AND email = ?"
        params.append(email.strip().lower())
    with connect(path) as conn:
        return conn.execute(query, params).rowcount == 1
