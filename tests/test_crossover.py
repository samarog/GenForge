"""Unit tests for optional arithmetic crossover in the genetic algorithm."""

import random
import unittest
from unittest.mock import patch

from genforge import genetic_algorithm as ga


class TestCrossover(unittest.TestCase):
    """Check crossover validity, determinism, and optional use in evolution."""

    # Preserve the global random state while making every test reproducible.
    def setUp(self):
        """Save the random state and start each test with a fixed seed."""
        self.previous_random_state = random.getstate()
        random.seed(20261218)

    # Keep tests isolated from each other and the rest of the test suite.
    def tearDown(self):
        """Restore the random state captured before this test."""
        random.setstate(self.previous_random_state)

    # Validate that crossover always produces legal four-attribute genotypes.
    def test_crossover_preserves_limits_across_many_samples(self):
        """Maintain integer attributes, minimums, and exactly 200 points."""
        minimums = [ga.MIN_HP, ga.MIN_ATTACK, ga.MIN_DEFENSE, ga.MIN_SPEED]

        for _ in range(500):
            parent_a, parent_b = ga.gene_generator(), ga.gene_generator()
            child = ga.crossover(parent_a, parent_b)
            with self.subTest(sample=_):
                self.assertEqual(len(child), 4)
                self.assertEqual(sum(child), 200)
                self.assertTrue(all(type(gene) is int for gene in child))
                self.assertTrue(all(
                    gene >= minimum
                    for gene, minimum in zip(child, minimums)
                ))

    # Ensure no crossover operation modifies either input parent list.
    def test_crossover_does_not_modify_the_parents(self):
        """Return a new list while preserving both source genotypes."""
        parent_a = [130, 30, 20, 20]
        parent_b = [50, 70, 40, 40]
        before_a, before_b = parent_a.copy(), parent_b.copy()

        child = ga.crossover(parent_a, parent_b)

        self.assertEqual(parent_a, before_a)
        self.assertEqual(parent_b, before_b)
        self.assertIsNot(child, parent_a)
        self.assertIsNot(child, parent_b)

    # Verify the expected arithmetic blend when no rounding is necessary.
    def test_midpoint_crossover_combines_both_parents(self):
        """Create the exact midpoint when a blending weight of 0.5 is used."""
        with patch.object(ga.random, "random", return_value=0.5):
            child = ga.crossover([130, 30, 20, 20], [50, 70, 40, 40])
        self.assertEqual(child, [90, 50, 30, 30])

    # Confirm that fractional rounding preserves the 200-point budget.
    def test_fractional_rounding_uses_largest_remainders(self):
        """Assign residual points without dropping or creating attributes."""
        with patch.object(ga.random, "random", return_value=0.5):
            child = ga.crossover([51, 49, 49, 51], [52, 48, 48, 52])
        self.assertEqual(child, [52, 49, 48, 51])
        self.assertEqual(sum(child), 200)

    # Check that the endpoints of the mixing coefficient copy one parent.
    def test_extreme_weights_preserve_each_parent(self):
        """Return A at weight 1 and B at weight 0, as separate lists."""
        parent_a = [130, 30, 20, 20]
        parent_b = [50, 70, 40, 40]
        with patch.object(ga.random, "random", return_value=1.0):
            child_a = ga.crossover(parent_a, parent_b)
        with patch.object(ga.random, "random", return_value=0.0):
            child_b = ga.crossover(parent_a, parent_b)
        self.assertEqual(child_a, parent_a)
        self.assertEqual(child_b, parent_b)
        self.assertIsNot(child_a, parent_a)
        self.assertIsNot(child_b, parent_b)

    # Confirm that identical parents produce the same genes without aliasing.
    def test_identical_parents_produce_identical_genes(self):
        """Keep gene values when both parent genotypes are equal."""
        parent = [80, 40, 40, 40]
        self.assertEqual(ga.crossover(parent, parent), parent)
        self.assertIsNot(ga.crossover(parent, parent), parent)

    # Reject parent genotypes that contain the wrong number of attributes.
    def test_invalid_parent_length_is_rejected(self):
        """Raise ValueError for genotypes without exactly four genes."""
        with self.assertRaises(ValueError):
            ga.crossover([130, 30, 40], [80, 40, 40, 40])

    # Validate integer attribute types, including Python booleans.
    def test_float_and_boolean_attributes_are_rejected(self):
        """Raise TypeError for float or bool gene values."""
        for invalid in ([50.0, 50, 50, 50], [True, 99, 50, 50]):
            with self.subTest(genes=invalid):
                with self.assertRaises(TypeError):
                    ga.crossover(invalid, [80, 40, 40, 40])

    # Reject input genotypes that violate the original point constraints.
    def test_invalid_point_limits_are_rejected(self):
        """Reject incorrect totals and values below the mandatory minimum."""
        for invalid in ([50, 50, 50, 51], [49, 51, 50, 50]):
            with self.subTest(genes=invalid):
                with self.assertRaises(ValueError):
                    ga.crossover([80, 40, 40, 40], invalid)

    # Preserve the original mutation-only route when crossover is disabled.
    def test_default_next_generation_never_uses_crossover(self):
        """Retain the previous genetic procedure by default."""
        results = [
            (f"Hero {i}", ga.gene_generator(), i / 100)
            for i in range(ga.POPULATION_SIZE)
        ]
        with patch.object(ga, "crossover") as mocked_crossover:
            with patch.object(ga.random, "random") as mocked_probability:
                population = ga.next_generation(results)
        mocked_crossover.assert_not_called()
        mocked_probability.assert_not_called()
        self.assertEqual(len(population), ga.POPULATION_SIZE)

    # Check that enabled crossover uses two parents for each non-elite slot.
    def test_enabled_crossover_combines_parents_before_mutation(self):
        """Use crossover for all 28 non-elite descendants at probability 1."""
        results = [
            (f"Hero {i}", [80, 40, 40, 40], i / 100)
            for i in range(ga.POPULATION_SIZE)
        ]
        results[1] = ("Other", [130, 30, 20, 20], 0.01)
        tournament_winners = [results[0], results[1]] * 28

        with patch.object(ga, "tournament_selection", side_effect=tournament_winners) as select:
            with patch.object(ga, "mutate", side_effect=lambda genes: genes.copy()) as mutate:
                with patch.object(ga, "crossover", wraps=ga.crossover) as crossover:
                    with patch.object(ga.random, "random", return_value=0.5):
                        population = ga.next_generation(
                            results, use_crossover=True, crossover_rate=1.0
                        )

        self.assertEqual(select.call_count, 56)
        self.assertEqual(crossover.call_count, 28)
        self.assertEqual(mutate.call_count, 28)
        self.assertEqual(len(population), 30)
        self.assertTrue(all(sum(child) == 200 for child in population))
        self.assertEqual(population[2:], [[105, 35, 30, 30]] * 28)

    # Ensure a probability of zero skips crossover even in experimental mode.
    def test_zero_crossover_rate_uses_only_mutation(self):
        """Skip the crossover operator when its probability is zero."""
        results = [
            (f"Hero {i}", ga.gene_generator(), i / 100)
            for i in range(ga.POPULATION_SIZE)
        ]
        with patch.object(ga, "crossover") as crossover:
            ga.next_generation(results, use_crossover=True, crossover_rate=0.0)
        crossover.assert_not_called()

    # Ensure the two elites are copied unchanged in experimental mode too.
    def test_enabled_crossover_keeps_both_elites(self):
        """Keep the best two genotypes without reusing mutable source lists."""
        results = [
            (f"Hero {i}", ga.gene_generator(), i / 100)
            for i in range(ga.POPULATION_SIZE)
        ]
        expected = [results[-1][1], results[-2][1]]
        population = ga.next_generation(results, use_crossover=True)
        self.assertEqual(population[:2], expected)
        self.assertIsNot(population[0], expected[0])
        self.assertIsNot(population[1], expected[1])

    # Prevent invalid probabilities from producing unexpected evolution modes.
    def test_invalid_crossover_rate_is_rejected(self):
        """Require probabilities in the inclusive interval from 0 to 1."""
        for invalid in (-0.1, 1.1, float("nan")):
            with self.subTest(rate=invalid):
                with self.assertRaises(ValueError):
                    ga.next_generation([], use_crossover=True, crossover_rate=invalid)


if __name__ == "__main__":
    unittest.main()
