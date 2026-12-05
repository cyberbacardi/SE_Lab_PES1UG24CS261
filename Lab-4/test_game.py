"""Standard-library tests: python -m unittest -v"""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from game import DIFFICULTIES, HangmanGame


def new_game(secret="python", difficulty="normal"):
    g = HangmanGame()
    g.difficulty = difficulty
    g.start_round()
    g.secret = secret
    return g


class GuessState(unittest.TestCase):
    def test_repeated_wrong_letter_costs_one_life(self):
        g = new_game()
        start = g.lives
        for _ in range(3):
            g.guess("z")
        self.assertEqual(g.lives, start - 1)
        self.assertEqual(g.wrong, {"z"})

    def test_repeated_correct_letter_counted_once(self):
        g = new_game()
        self.assertTrue(g.guess("p").startswith("Correct"))
        self.assertIn("already", g.guess("p"))
        self.assertEqual(g.guessed, {"p"})
        self.assertEqual(g.lives, DIFFICULTIES["normal"]["lives"])

    def test_invalid_input_changes_nothing(self):
        g = new_game()
        for bad in ["", "ab", "1", "!", " ", "é", "/x"]:
            g.guess(bad)
        self.assertEqual((g.lives, g.guessed, g.wrong), (6, set(), set()))


class Difficulty(unittest.TestCase):
    def test_lives_per_difficulty(self):
        for name, cfg in DIFFICULTIES.items():
            self.assertEqual(new_game(difficulty=name).lives, cfg["lives"])

    def test_scoring_and_hint(self):
        g = new_game("ab", "hard")
        g.guessed = {"a", "b"}
        g.streak = 1
        self.assertEqual(g.round_points(), (5 + 1 + 4) * 3)
        g.use_hint()
        self.assertEqual(g.round_points(), (5 + 1 + 4) * 3 - 3)

    def test_hint_only_once(self):
        g = new_game()
        self.assertIsNotNone(g.use_hint())
        self.assertIsNone(g.use_hint())

    def test_round_state_resets_between_rounds(self):
        g = new_game(difficulty="hard")
        g.guess("z"); g.use_hint()
        g.difficulty = "easy"
        g.start_round()
        self.assertEqual((g.lives, g.wrong, g.guessed, g.hint_used), (8, set(), set(), False))


class Session(unittest.TestCase):
    def play(self, inputs, secrets):
        g = HangmanGame()
        with patch("builtins.input", side_effect=inputs), \
             patch("random.choice", side_effect=secrets), \
             redirect_stdout(io.StringIO()) as out:
            g.run()
        return g, out.getvalue()

    def test_stats_persist_and_streak_resets(self):
        inputs = [
            "technology", "normal", *"python", "y",          # win
            "1", "2", *"python", "y",                         # win (streak 2)
            "technology", "hard", *"zqxjkw", "n",             # lose (4 lives on hard)
        ]
        g, out = self.play(inputs, ["python", "python", "python"])
        self.assertEqual((g.stats.rounds, g.stats.wins, g.stats.best_streak), (3, 2, 2))
        self.assertEqual(g.streak, 0)
        self.assertIn("rounds 3, wins 2, best streak 2", out)

    def test_quit_midround_does_not_record_round(self):
        g, out = self.play(["technology", "", "/quit"], ["python"])
        self.assertEqual(g.stats.rounds, 0)
        self.assertIn("Session summary", out)

    def test_feedback_printed_once(self):
        _, out = self.play(["technology", "", "z", "z", "/hint", "/hint", "/quit"], ["python"])
        self.assertEqual(out.count("Wrong: 'z' is not in the word."), 1)
        self.assertEqual(out.count("You already tried 'z'."), 1)
        self.assertEqual(out.count("Hint ("), 1)
        self.assertEqual(out.count("Hint already used"), 1)

    def test_bad_menu_input_reprompts(self):
        _, out = self.play(["nope", "9", "q"], [])
        self.assertEqual(out.count("Unknown category."), 2)


if __name__ == "__main__":
    unittest.main()
