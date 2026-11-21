"""Hotel booking helpers, hardened against bad input (Lab 7).

Each helper returns None for input it cannot interpret instead of raising.
"""
import re

_DAY_RANGE = re.compile(r"(\d{1,2})-(\d{1,2})", re.ASCII)
_ROOM_CODE = re.compile(r"([A-Za-z]+)-(\d+)", re.ASCII)


def nights_stayed(days):
    """'12-15' -> 3. None if malformed or check-out is before check-in."""
    if not isinstance(days, str):
        return None
    m = _DAY_RANGE.fullmatch(days.strip())
    if m is None:
        return None
    check_in, check_out = int(m.group(1)), int(m.group(2))
    if not (1 <= check_in <= 31 and 1 <= check_out <= 31):
        return None
    if check_out < check_in:
        return None
    return check_out - check_in


def room_floor(room_code):
    """'D-305' -> 3. None unless the code looks like <letters>-<digits>."""
    if not isinstance(room_code, str):
        return None
    m = _ROOM_CODE.fullmatch(room_code.strip())
    if m is None:
        return None
    return int(m.group(2)[0])


def booking_label(names_csv):
    """'ravi, priya' -> 'Ravi +1'. None if no usable guest name is given."""
    if not isinstance(names_csv, str):
        return None
    names = [n.strip() for n in names_csv.split(',') if n.strip()]
    if not names:
        return None
    lead = names[0]
    return lead[0].upper() + lead[1:] + " +" + str(len(names) - 1)


def _read(prompt):
    try:
        return input(prompt)
    except EOFError:
        return None


def _show(label, value):
    print(label, "Invalid input" if value is None else value)


def main():
    print("==== Running nights_stayed ====")
    _show("Nights:", nights_stayed(_read("Enter check-in and check-out day (e.g. 12-15): ")))
    print("\n==== Running room_floor ====")
    _show("Floor:", room_floor(_read("Enter a room code (e.g. D-305): ")))
    print("\n==== Running booking_label ====")
    _show("Booking Label:", booking_label(_read("Enter guest names as CSV (e.g. ravi, priya): ")))


if __name__ == "__main__":
    main()
