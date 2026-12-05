import random

from stats import SessionStats
from words import HINTS, WORDS

# Difficulty changes the lives available and the score multiplier.
DIFFICULTIES = {
    "easy": {"lives": 8, "multiplier": 1},
    "normal": {"lives": 6, "multiplier": 2},
    "hard": {"lives": 4, "multiplier": 3},
}
DEFAULT_DIFFICULTY = "normal"

BASE_POINTS = 5     # awarded for every win
HINT_PENALTY = 3    # taken off the round's points when a hint was used
QUIT = "quit"       # sentinel returned by play_round when the player quits


class HangmanGame:
    def __init__(self):
        # Session state: lives for the whole run.
        self.stats = SessionStats()
        self.score = 0
        self.streak = 0
        self.category = "technology"
        self.difficulty = DEFAULT_DIFFICULTY
        # Round state: reset by start_round().
        self.secret = ""
        self.guessed = set()
        self.wrong = set()
        self.max_lives = DIFFICULTIES[DEFAULT_DIFFICULTY]["lives"]
        self.lives = self.max_lives
        self.hint_used = False

    # ----- round setup -----------------------------------------------------
    def start_round(self):
        settings = DIFFICULTIES[self.difficulty]
        self.secret = random.choice(WORDS[self.category])
        self.guessed.clear()
        self.wrong.clear()
        self.max_lives = settings["lives"]
        self.lives = self.max_lives
        self.hint_used = False

    # ----- round queries ---------------------------------------------------
    def masked(self):
        return " ".join(ch if ch in self.guessed else "_" for ch in self.secret)

    def won(self):
        return all(ch in self.guessed for ch in set(self.secret))

    def round_points(self):
        """Points for a won round: difficulty multiplier applied, hint cost deducted."""
        multiplier = DIFFICULTIES[self.difficulty]["multiplier"]
        points = (BASE_POINTS + self.streak + self.lives) * multiplier
        if self.hint_used:
            points -= HINT_PENALTY
        return max(0, points)

    # ----- player actions --------------------------------------------------
    def guess(self, letter):
        """Apply one guess. Invalid or repeated input never changes state."""
        if len(letter) != 1 or not (letter.isascii() and letter.isalpha()):
            return "Enter a single letter (a-z)."
        if letter in self.guessed or letter in self.wrong:
            return f"You already tried '{letter}'."
        if letter in self.secret:
            self.guessed.add(letter)
            return f"Correct: '{letter}' is in the word."
        self.wrong.add(letter)
        self.lives -= 1
        return f"Wrong: '{letter}' is not in the word."

    def use_hint(self):
        """Return the hint text, or None if the hint was already used."""
        if self.hint_used:
            return None
        self.hint_used = True
        return HINTS.get(self.secret, "No hint available.")

    # ----- one round -------------------------------------------------------
    def play_round(self):
        """Play a round. Returns True if finished, QUIT if the player quit."""
        self.start_round()
        while self.lives > 0 and not self.won():
            print("\nWord:", self.masked())
            print("Wrong:", " ".join(sorted(self.wrong)) or "-")
            print(
                f"Lives: {self.lives}/{self.max_lives}  Score: {self.score}  "
                f"Streak: {self.streak}  Difficulty: {self.difficulty}"
            )
            raw = self.read("Letter, /hint, /help, or /quit: ")
            if raw is None or raw == "/quit":
                return QUIT
            if raw == "/help":
                print("Type one letter to guess. /hint gives a clue (costs "
                      f"{HINT_PENALTY} points, once per round). /quit ends the game.")
                continue
            if raw == "/hint":
                hint = self.use_hint()
                if hint:
                    print(f"Hint (costs {HINT_PENALTY} points if you win): {hint}")
                else:
                    print("Hint already used this round.")
                continue
            print(self.guess(raw))

        won = self.won()
        if won:
            self.streak += 1
            points = self.round_points()
            self.score += points
            print(f"Solved: {self.secret}  (+{points} points)")
        else:
            self.streak = 0
            print("Out of lives. The word was:", self.secret)
        self.stats.record(won, self.streak)
        return True

    # ----- input helpers ---------------------------------------------------
    @staticmethod
    def read(prompt):
        """Read one normalised line; None on end of input."""
        try:
            return input(prompt).strip().lower()
        except EOFError:
            return None

    def choose_category(self):
        """Returns True when a category is set, False when the player quits."""
        names = list(WORDS)
        while True:
            print("\nCategories:", ", ".join(f"{i}) {n}" for i, n in enumerate(names, 1)))
            raw = self.read("Choose category (name or number) or q: ")
            if raw is None or raw in ("q", "/quit"):
                return False
            if raw.isdigit() and 1 <= int(raw) <= len(names):
                raw = names[int(raw) - 1]
            if raw in WORDS:
                self.category = raw
                return True
            print("Unknown category.")

    def choose_difficulty(self):
        """Returns True when a difficulty is set, False when the player quits."""
        names = list(DIFFICULTIES)
        while True:
            options = ", ".join(
                f"{i}) {n} ({DIFFICULTIES[n]['lives']} lives, x{DIFFICULTIES[n]['multiplier']})"
                for i, n in enumerate(names, 1)
            )
            print("\nDifficulty:", options)
            raw = self.read(f"Choose difficulty [{self.difficulty}] or q: ")
            if raw is None or raw in ("q", "/quit"):
                return False
            if raw == "":
                return True  # keep the current difficulty
            if raw.isdigit() and 1 <= int(raw) <= len(names):
                raw = names[int(raw) - 1]
            if raw in DIFFICULTIES:
                self.difficulty = raw
                return True
            print("Unknown difficulty.")

    def ask_again(self):
        while True:
            raw = self.read("Another round? [y/n]: ")
            if raw in ("y", "yes"):
                return True
            if raw is None or raw in ("n", "no"):
                return False
            print("Please answer y or n.")

    def print_summary(self):
        s = self.stats
        print(f"\nSession summary: rounds {s.rounds}, wins {s.wins}, "
              f"best streak {s.best_streak}, final score {self.score}")

    # ----- session ---------------------------------------------------------
    def run(self):
        print("Hangman Challenge")
        print("A session consists of multiple rounds.")
        while self.choose_category() and self.choose_difficulty():
            if self.play_round() == QUIT:
                break
            if not self.ask_again():
                break
        self.print_summary()
