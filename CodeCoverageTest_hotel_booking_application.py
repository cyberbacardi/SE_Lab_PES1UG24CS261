"""Lab 6 - statement (code) coverage tests for hotel_booking.py.

Run:  coverage run -m pytest CodeCoverageTest_hotel_booking_application.py
      coverage report -m
"""
import pytest
from hotel_booking import booking_cost, cancellation_refund, room_upgrade


def test_basic_standard_stay():
    assert booking_cost("standard", 2, 2, False) == 4000


def test_rejects_unknown_room():
    with pytest.raises(ValueError):
        booking_cost("villa", 1, 1, False)


def test_rejects_zero_nights():
    with pytest.raises(ValueError):
        booking_cost("deluxe", 0, 1, False)


def test_peak_season_extra_guest_and_week_discount():
    # rate 2000 -> 2500 (peak); 7 nights = 17500; +1 guest = 3500; total 21000; -10%
    assert booking_cost("standard", 7, 3, True) == 18900


def test_refund_full():
    assert cancellation_refund(2000, 14, False) == 2000


def test_refund_half_plus_member_bonus():
    assert cancellation_refund(2000, 4, True) == 1500


def test_refund_none():
    assert cancellation_refund(2000, 0, False) == 0


def test_upgrade_blocked_when_full():
    assert room_upgrade("deluxe", True, 0) == "deluxe"


def test_upgrade_standard_to_deluxe():
    assert room_upgrade("standard", True, 3) == "deluxe"


def test_upgrade_deluxe_to_suite():
    assert room_upgrade("deluxe", True, 3) == "suite"


def test_upgrade_nothing_above_suite():
    assert room_upgrade("suite", True, 3) == "suite"
