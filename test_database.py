from datetime import date, time, timedelta

import pytest

import database as db

TOMORROW = date.today() + timedelta(days=1)


@pytest.fixture
def path(tmp_path):
    p = str(tmp_path / "test.db")
    db.init_db(p)
    return p


def book(path, start=time(10), end=time(12), attendees=5, day=TOMORROW):
    return db.create_booking(1, "Test User", "test@example.com", day,
                             start, end, attendees, path=path)


def test_cost_is_per_hour(path):
    assert book(path)[1] == 1600.0


def test_overlap_rejected(path):
    book(path)
    with pytest.raises(ValueError, match="already booked"):
        book(path, time(11), time(13))


def test_back_to_back_allowed(path):
    book(path)
    book(path, time(12), time(13))


@pytest.mark.parametrize("kwargs", [
    {"attendees": 11},
    {"end": time(9)},
    {"day": date.today() - timedelta(days=1)},
])
def test_invalid_input_rejected(path, kwargs):
    with pytest.raises(ValueError):
        book(path, **kwargs)


def test_cancel_needs_matching_email_and_frees_slot(path):
    booking_id, _ = book(path)
    assert not db.cancel_booking(booking_id, "other@example.com", path=path)
    assert db.cancel_booking(booking_id, "TEST@example.com", path=path)
    book(path)


def test_duplicate_room_rejected(path):
    with pytest.raises(ValueError):
        db.add_room("Board Room", 5, 100, path=path)
