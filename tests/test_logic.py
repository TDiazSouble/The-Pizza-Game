"""Tests for the game rules. Run from the project folder with: python -m unittest"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ThePizzaGame import check_guess, decode, encode, new_password, parse_scores


class PasswordTest(unittest.TestCase):

    def test_four_different_digits(self):
        for _ in range(500):
            password = new_password()
            self.assertEqual(len(password), 4)
            self.assertEqual(len(set(password)), 4)
            self.assertTrue(all(d.isdigit() for d in password))


class CheckGuessTest(unittest.TestCase):

    def test_win(self):
        self.assertEqual(check_guess(list('1234'), '1234'), (4, 4, True))

    def test_how_to_play_examples(self):
        # '1782' against '1082': 1, 8 and 2 are in place
        self.assertEqual(check_guess(list('1082'), '1782')[0], 3)
        # '0231' against '8012': 0, 2 and 1 are in the password
        self.assertEqual(check_guess(list('8012'), '0231')[1], 3)

    def test_right_digits_wrong_places(self):
        self.assertEqual(check_guess(list('1234'), '4321'), (0, 4, False))

    def test_nothing_right(self):
        self.assertEqual(check_guess(list('1234'), '5678'), (0, 0, False))

    def test_repeated_digits_count_once(self):
        self.assertEqual(check_guess(list('1234'), '1111'), (1, 1, False))


class ScoresTest(unittest.TestCase):

    def test_sorted_by_tries_and_ties_kept(self):
        text = 'Mejores puntajes:\n---\nUser: Ana - 5\nUser: Tomas - 3\nUser: Juan - 5'
        self.assertEqual(parse_scores(text), [(3, 'Tomas'), (5, 'Ana'), (5, 'Juan')])

    def test_malformed_lines_are_skipped(self):
        self.assertEqual(parse_scores('User: Ana - x\nrandom text\nUser: Leo - 7'), [(7, 'Leo')])

    def test_empty(self):
        self.assertEqual(parse_scores('Mejores puntajes:\n---'), [])


class SaveEncodingTest(unittest.TestCase):

    def test_round_trip(self):
        text = 'Mejores puntajes:\n---\nUser: Tomás - 3'
        self.assertEqual(decode(encode(text)), text)

    def test_not_plain_text(self):
        self.assertNotIn('User', encode('User: Tomas - 3'))


if __name__ == '__main__':
    unittest.main()
