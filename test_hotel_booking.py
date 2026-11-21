"""Lab 7 - Hypothesis fuzz tests for hotel_booking.py.  Run: python -m pytest test_hotel_booking.py"""
from hypothesis import given, settings, strategies as st
import hotel_booking as hb

settings.register_profile("lab7", max_examples=300, deadline=None)
settings.load_profile("lab7")

# Wild inputs plus "nearly valid" shapes so edge cases get reached.
inputs = st.one_of(
    st.none(), st.integers(), st.text(),
    st.from_regex(r"\A[0-9\-]{0,7}\Z"),
    st.from_regex(r"\A[A-Za-z]{0,3}-?[0-9 ]{0,4}\Z"),
    st.from_regex(r"\A[a-z ,]{0,12}\Z"),
)


# ---- 1. nothing may raise
@given(inputs)
def test_nights_stayed_never_raises(x):
    hb.nights_stayed(x)


@given(inputs)
def test_room_floor_never_raises(x):
    hb.room_floor(x)


@given(inputs)
def test_booking_label_never_raises(x):
    hb.booking_label(x)


# ---- 2. results must be correct for valid input
@given(st.integers(1, 31), st.integers(1, 31))
def test_nights_is_difference_or_none(a, b):
    r = hb.nights_stayed(f"{a}-{b}")
    assert r == b - a if b >= a else r is None


@given(st.integers(1, 31), st.integers(1, 31))
def test_nights_never_negative(a, b):
    r = hb.nights_stayed(f"{a}-{b}")
    assert r is None or r >= 0


@given(st.sampled_from("ABCD"), st.integers(1, 9), st.integers(0, 99))
def test_floor_is_first_digit(block, floor, room):
    assert hb.room_floor(f"{block}-{floor}{room:02d}") == floor


@given(st.lists(st.from_regex(r"\A[a-z]{1,8}\Z"), min_size=1, max_size=5))
def test_label_lead_name_and_count(names):
    lead = names[0]
    assert hb.booking_label(", ".join(names)) == lead.capitalize() + f" +{len(names) - 1}"


# ---- 3. return types are always sane
@given(inputs)
def test_return_types(x):
    assert hb.nights_stayed(x) is None or isinstance(hb.nights_stayed(x), int)
    assert hb.room_floor(x) is None or isinstance(hb.room_floor(x), int)
    assert hb.booking_label(x) is None or isinstance(hb.booking_label(x), str)
