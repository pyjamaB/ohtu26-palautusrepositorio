import unittest

from index import default_matcher
from player import Player
from query_parser import parse


class QueryParserTests(unittest.TestCase):
    def test_team_equality(self):
        matcher = parse("team = NYR")

        self.assertTrue(matcher.test(Player("Player", "NYR", 0, 0)))
        self.assertFalse(matcher.test(Player("Player", "BOS", 0, 0)))

    def test_numeric_comparisons(self):
        self.assertTrue(parse("goals >= 10").test(Player("Player", "NYR", 10, 0)))
        self.assertFalse(parse("goals >= 10").test(Player("Player", "NYR", 9, 0)))
        self.assertTrue(parse("assists < 10").test(Player("Player", "NYR", 0, 9)))
        self.assertFalse(parse("assists < 10").test(Player("Player", "NYR", 0, 10)))
        self.assertTrue(parse("points >= 50").test(Player("Player", "NYR", 25, 25)))
        self.assertFalse(parse("points >= 50").test(Player("Player", "NYR", 24, 25)))

    def test_and_conditions(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        self.assertTrue(matcher.test(Player("Player", "NYR", 10, 0)))
        self.assertFalse(matcher.test(Player("Player", "NYR", 20, 0)))
        self.assertFalse(matcher.test(Player("Player", "BOS", 10, 0)))

    def test_and_has_precedence_over_or(self):
        matcher = parse("team = PHI or team = EDM and points >= 50")

        self.assertTrue(matcher.test(Player("Player", "PHI", 0, 0)))
        self.assertTrue(matcher.test(Player("Player", "EDM", 25, 25)))
        self.assertFalse(matcher.test(Player("Player", "EDM", 24, 25)))
        self.assertFalse(matcher.test(Player("Player", "BOS", 25, 25)))

    def test_requested_query_matches_example_players(self):
        matcher = parse("team = NYR and goals >= 10 and goals < 20")

        players = [
            Player("Alexis Lafreniere", "NYR", 17, 28),
            Player("Jonny Brodzinski", "NYR", 12, 7),
            Player("Adam Fox", "NYR", 10, 51),
            Player("Player", "NYR", 20, 10),
            Player("Player", "BOS", 17, 28),
        ]

        self.assertEqual(
            [player.name for player in players if matcher.test(player)],
            ["Alexis Lafreniere", "Jonny Brodzinski", "Adam Fox"],
        )

    def test_default_matcher_preserves_existing_query(self):
        matcher = default_matcher()

        self.assertTrue(matcher.test(Player("Player", "PHI", 0, 10)))
        self.assertFalse(matcher.test(Player("Player", "PHI", 10, 10)))
        self.assertTrue(matcher.test(Player("Player", "EDM", 25, 25)))
        self.assertFalse(matcher.test(Player("Player", "EDM", 25, 24)))
        self.assertFalse(matcher.test(Player("Player", "BOS", 25, 25)))

    def test_invalid_queries_raise_value_error(self):
        invalid_queries = [
            "",
            "team =",
            "team = NYR and",
            "team NYR",
            "goals >= ten",
            "points = 20",
            "name >= 3",
            "team >= NYR",
            "team = NYR xor goals >= 1",
            "team = NYR @",
            "goals < -1",
        ]

        for query in invalid_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    parse(query)


if __name__ == "__main__":
    unittest.main()
