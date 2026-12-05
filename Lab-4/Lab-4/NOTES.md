# Lab 4 - Hangman: what changed

Code lives in the repo root (`game.py`, `main.py`, ...) so `python main.py` still works.
Run the tests with `python -m unittest -v` (standard library only).

**Still to add to this folder:** before/after videos and the exported chat history (see checklist in README).

## Task 1 - guess-state bug (reproduced, then fixed)
Original `guess()` only checked `self.guessed` (correct letters), so a repeated wrong letter was
never seen as "already tried": `z, z, z` cost three lives.
Fix: the check is now `letter in self.guessed or letter in self.wrong`.

## Task 2 - session model
`SessionStats` is created once in `HangmanGame.__init__` and `record(won, streak)` is called at the
end of every finished round. `start_round()` resets only the word, guessed/wrong sets, lives and
hint flag. A quit mid-round is not counted as a round. The session summary prints on every exit.

## Task 3 - difficulty and scoring
| Difficulty | Lives | Multiplier |
|---|---|---|
| easy | 8 | x1 |
| normal | 6 | x2 |
| hard | 4 | x3 |

Win points = (5 + streak + lives left) x multiplier, minus 3 if the hint was used (never below 0).
The hint cost is applied once, at round end, so it is consistent and cannot be floored mid-round.
Category and difficulty are chosen at the start of every round.

## Task 4 - input and feedback
- Letters: non-letters, multi-character, empty and non-ASCII input are rejected without changing state.
- Feedback names the actual action once ("Wrong: 'z' is not in the word.", "You already tried 'z'.").
- `/hint` works once per round; a second `/hint` is reported and costs nothing. `/help` added.
- Category and difficulty accept a name or a number; bad input re-prompts. `q`, `/quit` and end of input quit cleanly.
- "Another round?" accepts y/yes/n/no and re-asks on anything else.
