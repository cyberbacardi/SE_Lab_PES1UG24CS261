# Issues found and fixed (line numbers refer to the original file)

| Issue | Type | Line(s) | Description | Fix Approach |
|-------|------|---------|-------------|--------------|
| SQL injection via string formatting (Bandit B608) | Security (Medium) | 10 | `registerPet` builds the INSERT with `%` formatting, so a name such as `x'); DROP TABLE pets;--` is executed as SQL. | Use a parameterised query: `VALUES (?, ?, ?, 0)` with a values tuple. |
| Silent `try/except/pass` (Bandit B110) | Security (Low) / Bug | 33-37 | `clearUnadopted` swallows every error, so a failed delete goes unnoticed. | Catch `sqlite3.Error` only and log it with `logging.exception`. |
| Weak random generator for codes (Bandit B311) | Security (Low) | 21-22 | `random.randint` is predictable; adoption codes should not be guessable. | Use `secrets.randbelow(9000) + 1000` (same 1000-9999 range). |
| Mutable default argument (Pylint W0102) | Bug | 9 | `tags=[]` is created once and shared, so tags leak between calls. | Default to `None`, create a new list inside the function. |
| Bare `except` (Flake8 E722, Pylint W0702) | Bug | 29 | Catches everything, including `KeyboardInterrupt`; also hid the `TypeError` when no pet was available. | Catch `sqlite3.Error` only and check `if row` explicitly instead of relying on an exception. |
| Broad `except Exception` (Pylint W0718) | Code quality | 35 | Too general; hides unrelated bugs. | Narrow to `sqlite3.Error`. |
| Global state (Pylint W0603) | Design | 14-16 | `global adoption_count` and a module-level connection make the code hard to test and reuse. | Moved into a `ShelterRegister` class holding `conn` and `adoption_count`. |
| Naming (Pylint C0103 / Flake8-naming) | Style | 9, 21, 25, 33, 40 | camelCase function names (`registerPet`, `adoptionCode`, ...). | Renamed to snake_case (`register_pet`, `adoption_code`, ...). |
| Missing docstrings (Pylint C0114/C0116) | Style | module, all functions | No module or function documentation. | Added docstrings. |
| Line too long (Flake8 E501) | Style | 5, 10, 27 | Lines of 103-116 characters (limit 79). | Wrapped strings and calls. |
| Multiple statements on one line (Flake8 E701) | Style | 41 | `if ...: return` on one line. | Split into two lines. |
| `main()` runs on import | Design | 55 | The demo executes whenever the module is imported. | Added `if __name__ == "__main__":` guard. |

## Commits
1. Flake8 fixes (E501, E701, E722)
2. Bandit fixes (B608, B110, B311)
3. Pylint fixes (docstrings, naming, global, mutable default, main guard)
