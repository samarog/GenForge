# ============================================================
# GenForge - Fitness Unit Tests
#
# Purpose:
# Verify that the fitness evaluator correctly ranks battle
# outcomes and rejects invalid input values.
# ============================================================

"""Unit tests for the fitness scoring rules used by GenForge."""

# Import Python's standard unit testing framework.
import unittest

# Import the class responsible for evaluating battle performance.
from genforge.fitness import Fitness


class TestFitness(unittest.TestCase):
    """
    Verify fitness priorities, score boundaries, and input validation.

    Each test checks one rule of the fitness calculation, such as
    prioritizing victories, rewarding faster wins, or validating HP.
    """

    # --------------------------------------------------------
    # TEST SETUP
    # --------------------------------------------------------

    # Creates a fresh Fitness evaluator for each test.
    def setUp(self):
        """Create a fresh fitness evaluator before each test."""

        # unittest calls setUp() before every test method.
        # Using a new evaluator helps keep the tests independent.
        self.evaluator = Fitness()

    # --------------------------------------------------------
    # HELPER METHOD - FITNESS CALCULATION
    # --------------------------------------------------------

    # Helper method that calculates fitness using default battle parameters.
    def score(
        self,
        hero_won: bool,
        turns: int = 3,
        hero_initial_hp: int = 100,
        hero_remaining_hp: int = 50,
        monster_initial_hp: int = 100,
        monster_remaining_hp: int = 50,
    ) -> float:
        """
        Calculate fitness using default battle values.

        Individual tests override only the parameters needed
        for their specific scenario, making comparisons clearer.
        """

        # Delegate the actual calculation to the project's Fitness class.
        # This method only provides convenient default arguments.
        return self.evaluator.calculate_fitness(
            hero_won=hero_won,
            turns=turns,
            hero_initial_hp=hero_initial_hp,
            hero_remaining_hp=hero_remaining_hp,
            monster_initial_hp=monster_initial_hp,
            monster_remaining_hp=monster_remaining_hp,
        )

    # --------------------------------------------------------
    # TEST 1 - VICTORIES MUST OUTSCORE DEFEATS
    # --------------------------------------------------------

    # Ensures that victories always score higher than defeats.
    def test_victory_scores_higher_than_defeat(self):
        """Any valid victory must score higher than any valid defeat."""

        # Choose deliberately unfavorable conditions for the victory:
        # many turns and almost no remaining hero HP.
        victory = self.score(True, turns=50, hero_remaining_hp=1)

        # Compare against a defeat where the monster has only 1 HP left.
        # Even a near-victory defeat must score below a real victory.
        defeat = self.score(False, monster_remaining_hp=1)

        # assertGreater(first, second) succeeds only if first > second.
        self.assertGreater(victory, defeat)

    # --------------------------------------------------------
    # TEST 2 - FASTER VICTORIES SHOULD SCORE HIGHER
    # --------------------------------------------------------

    # Verifies that faster victories receive higher fitness scores.
    def test_faster_victory_has_higher_fitness(self):
        """With equal remaining HP, fewer turns must improve victory fitness."""

        # Keep remaining HP identical and change only battle duration.
        fast = self.score(True, turns=2, hero_remaining_hp=60)
        slow = self.score(True, turns=5, hero_remaining_hp=60)

        # Winning in fewer turns should be rewarded.
        self.assertGreater(fast, slow)

    # --------------------------------------------------------
    # TEST 3 - REMAINING HP BREAKS TIES BETWEEN VICTORIES
    # --------------------------------------------------------

    # Rewards higher remaining HP when victories take the same number of turns.
    def test_more_remaining_hp_improves_equal_turn_victories(self):
        """With equal turns, the winner with more HP must score higher."""

        # Both victories take three turns; only the hero's final HP differs.
        healthy = self.score(True, turns=3, hero_remaining_hp=90)
        injured = self.score(True, turns=3, hero_remaining_hp=10)

        # The healthier victorious hero should receive a better score.
        self.assertGreater(healthy, injured)

    # --------------------------------------------------------
    # TEST 4 - MORE DAMAGE SHOULD IMPROVE DEFEAT FITNESS
    # --------------------------------------------------------

    # Rewards defeats that cause more damage to the Monster.
    def test_more_damage_improves_defeat_fitness(self):
        """In defeat, dealing more damage to the monster must improve fitness."""

        # The monster begins with 100 HP in both scenarios.
        # A monster ending with 20 HP received 80 damage;
        # a monster ending with 80 HP received only 20 damage.
        more_damage = self.score(False, monster_remaining_hp=20)
        less_damage = self.score(False, monster_remaining_hp=80)

        # Even when the hero loses, dealing more damage is rewarded.
        self.assertGreater(more_damage, less_damage)

    # --------------------------------------------------------
    # TEST 5 - DEFEAT WITHOUT DAMAGE SHOULD SCORE ZERO
    # --------------------------------------------------------

    # Ensures that a defeat without damage scores zero.
    def test_defeat_without_damage_scores_zero(self):
        """A defeated hero scores zero when the monster loses no HP."""

        # The monster keeps all 100 HP, so the hero dealt no damage.
        self.assertEqual(self.score(False, monster_remaining_hp=100), 0.0)

    # --------------------------------------------------------
    # TEST 6 - PERFECT ONE-TURN VICTORY
    # --------------------------------------------------------

    # Verifies that a perfect one-turn victory scores 1.0.
    def test_one_turn_victory_with_full_hp_scores_one(self):
        """A one-turn victory with no lost HP has the maximum fitness score."""

        # The hero wins immediately and retains all initial HP.
        # assertAlmostEqual is appropriate for floating-point results.
        self.assertAlmostEqual(
            self.score(True, turns=1, hero_remaining_hp=100),
            1.0,
        )

    # --------------------------------------------------------
    # TEST 7 - FITNESS MUST STAY WITHIN THE EXPECTED RANGE
    # --------------------------------------------------------

    # Ensures that fitness scores remain between 0 and 1.
    def test_fitness_is_between_zero_and_one(self):
        """Representative valid victories and defeats must stay within [0, 1]."""

        # Each tuple contains:
        # (hero_won, turns, hero_remaining_hp, monster_remaining_hp).
        # The sample includes fast/slow victories and several defeats.
        for hero_won, turns, hero_hp, monster_hp in (
            (True, 1, 100, 0),
            (True, 2, 1, 0),
            (True, 50, 1, 0),
            (False, 1, 0, 100),
            (False, 10, 0, 1),
            (False, 50, 0, 0),
        ):
            # Report each scenario separately if a check fails.
            with self.subTest(hero_won=hero_won, turns=turns):
                result = self.score(
                    hero_won,
                    turns=turns,
                    hero_remaining_hp=hero_hp,
                    monster_remaining_hp=monster_hp,
                )

                # Fitness values must be between 0 and 1, inclusive.
                self.assertGreaterEqual(result, 0.0)
                self.assertLessEqual(result, 1.0)

    # --------------------------------------------------------
    # TEST 8 - INVALID TURN COUNTS MUST BE REJECTED
    # --------------------------------------------------------

    # Rejects battles with zero or negative turns.
    def test_zero_and_negative_turns_are_rejected(self):
        """The evaluator must reject nonpositive battle durations."""

        # A completed battle cannot have zero or negative turns.
        for turns in (0, -1):
            with self.subTest(turns=turns):
                # Invalid turn counts should raise ValueError.
                with self.assertRaises(ValueError):
                    self.score(True, turns=turns)

    # --------------------------------------------------------
    # TEST 9 - INITIAL HP MUST BE POSITIVE
    # --------------------------------------------------------

    # Rejects invalid initial HP values.
    def test_nonpositive_initial_hp_is_rejected(self):
        """Initial HP must be positive for both participants."""

        # Test zero and negative initial HP for both characters.
        # Remaining HP is set to zero in each corresponding case.
        for fields in (
            {"hero_initial_hp": 0, "hero_remaining_hp": 0},
            {"hero_initial_hp": -1, "hero_remaining_hp": 0},
            {"monster_initial_hp": 0, "monster_remaining_hp": 0},
            {"monster_initial_hp": -1, "monster_remaining_hp": 0},
        ):
            with self.subTest(fields=fields):
                # Fitness ratios cannot use an invalid initial HP value.
                with self.assertRaises(ValueError):
                    self.score(True, **fields)

    # --------------------------------------------------------
    # TEST 10 - HERO REMAINING HP MUST BE VALID
    # --------------------------------------------------------

    # Rejects invalid remaining HP values for the Hero.
    def test_invalid_hero_remaining_hp_is_rejected(self):
        """Remaining hero HP cannot be negative or exceed its initial HP."""

        # The default initial HP is 100; -1 and 101 are invalid.
        for remaining_hp in (-1, 101):
            with self.subTest(remaining_hp=remaining_hp):
                with self.assertRaises(ValueError):
                    self.score(True, hero_remaining_hp=remaining_hp)

    # --------------------------------------------------------
    # TEST 11 - MONSTER REMAINING HP MUST BE VALID
    # --------------------------------------------------------

    # Rejects invalid remaining HP values for the Monster.
    def test_invalid_monster_remaining_hp_is_rejected(self):
        """Remaining monster HP cannot be negative or exceed its initial HP."""

        # The default initial HP is 100; -1 and 101 are invalid.
        for remaining_hp in (-1, 101):
            with self.subTest(remaining_hp=remaining_hp):
                with self.assertRaises(ValueError):
                    self.score(False, monster_remaining_hp=remaining_hp)


# ============================================================
# TEST EXECUTION
# ============================================================

# Run the tests when this module is executed directly.
# unittest discovery can also import the class without this block running.
if __name__ == "__main__":
    unittest.main()
