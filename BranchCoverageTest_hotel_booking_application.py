"""Lab 6 - branch coverage tests for hotel_booking.py.

Every if/elif decision is driven to both its True and False outcome.
Run:  coverage run --branch -m pytest BranchCoverageTest_hotel_booking_application.py
      coverage report -m
"""
import pytest
from hotel_booking import booking_cost, cancellation_refund, room_upgrade


# ---- booking_cost: room valid? | nights < 1? | peak? | guests > 2? | nights >= 7?
@pytest.mark.parametrize("args,expected", [
    (("standard", 1, 2, False), 2000),     # all four optional branches False, nights boundary = 1
    (("suite", 3, 2, True), 22500),        # peak True only: 7500 * 3
    (("standard", 3, 5, False), 10500),    # guests > 2 only: 6000 + 3*500*3
    (("deluxe", 7, 2, False), 22050),      # nights == 7 boundary: 24500 - 2450
    (("deluxe", 6, 2, False), 21000),      # nights == 6, discount skipped
    (("standard", 10, 4, True), 31500),    # all branches True: 25000 + 10000 = 35000 - 3500
])
def test_booking_cost_paths(args, expected):
    assert booking_cost(*args) == expected


@pytest.mark.parametrize("room,nights", [("hostel", 2), ("standard", -1)])
def test_booking_cost_errors(room, nights):
    with pytest.raises(ValueError):
        booking_cost(room, nights, 1, False)


# ---- cancellation_refund: days >= 7 | days >= 2 | else, then is_member
@pytest.mark.parametrize("days,member,expected", [
    (7, False, 1000),    # first if True (boundary)
    (20, True, 1000),    # first if True, member bonus never reached
    (2, False, 500),     # elif True (boundary), member False
    (5, True, 750),      # elif True, member True
    (1, False, 0),       # else, member False
    (1, True, 250),      # else, member True
])
def test_cancellation_refund_paths(days, member, expected):
    assert cancellation_refund(1000, days, member) == expected


# ---- room_upgrade: rooms_free == 0 | standard+member | deluxe+member
@pytest.mark.parametrize("room,member,free,expected", [
    ("standard", True, 0, "standard"),    # no rooms free
    ("standard", True, 4, "deluxe"),      # first elif True
    ("standard", False, 4, "standard"),   # first elif False (member False)
    ("deluxe", True, 4, "suite"),         # second elif True
    ("deluxe", False, 4, "deluxe"),       # second elif False (member False)
    ("suite", True, 4, "suite"),          # falls through both
])
def test_room_upgrade_paths(room, member, free, expected):
    assert room_upgrade(room, member, free) == expected
