"""Unit tests for non-invasive fitness-distribution diagnostics."""

import unittest
from copy import deepcopy

from genforge.fitness_diagnostics import analyze_fitness_distribution


class TestFitnessDiagnostics(unittest.TestCase):
    """Verify fitness statistics without executing or modifying battles."""

    # Rejects an empty population because no fitness distribution exists.
    def test_empty_population_is_rejected(self):
        """Raise ValueError when no individuals have been evaluated."""
        with self.assertRaises(ValueError):
            analyze_fitness_distribution([])

    # Counts different genotypes with the same fitness as a displayed tie.
    def test_equal_fitness_values_form_one_group(self):
        """Recognize a fitness plateau across different genotypes."""
        results = [
            ("A", [54, 117, 3, 26], 1.0),
            ("B", [55, 118, 2, 25], 1.0),
            ("C", [50, 78, 47, 25], 1.0),
        ]
        data = analyze_fitness_distribution(results)
        self.assertEqual(data["unique_fitness_4dp"], 1)
        self.assertEqual(data["most_common_fitness_count"], 3)
        self.assertEqual(data["best_fitness_4dp_count"], 3)
        self.assertEqual(data["fitness_std_dev"], 0.0)

    # Matches the four decimal places shown in the existing console output.
    def test_scores_are_grouped_using_display_precision(self):
        """Group nearby fitness scores that print identically to four places."""
        results = [
            ("A", [50, 80, 40, 30], 0.728341),
            ("B", [51, 79, 40, 30], 0.728349),
            ("C", [52, 78, 40, 30], 0.7284),
        ]
        data = analyze_fitness_distribution(results)
        self.assertEqual(data["unique_fitness_4dp"], 2)
        self.assertEqual(data["most_common_fitness_count"], 2)
        self.assertEqual(data["most_common_fitness_4dp"], 0.7283)

    # Detects the most frequent score even if it is not the best score.
    def test_most_common_score_is_not_necessarily_the_best(self):
        """Keep the most frequent value separate from the best-score tie count."""
        results = [
            ("A", [], 0.7283),
            ("B", [], 0.7283),
            ("C", [], 1.0),
        ]
        data = analyze_fitness_distribution(results)
        self.assertEqual(data["most_common_fitness_count"], 2)
        self.assertEqual(data["best_fitness_4dp_count"], 1)

    # Uses the current fitness contract to infer victories without combat changes.
    def test_victory_count_uses_existing_fitness_boundary(self):
        """Count values above 0.5 as victories under the current formula."""
        results = [
            ("Loss A", [], 0.0),
            ("Loss B", [], 0.49),
            ("Win A", [], 0.6),
            ("Win B", [], 1.0),
        ]
        data = analyze_fitness_distribution(results)
        self.assertEqual(data["victory_count"], 2)
        self.assertEqual(data["victory_percentage"], 50.0)

    # Verifies a population's dispersion rather than only its best fitness.
    def test_standard_deviation_is_population_based(self):
        """Calculate population standard deviation using all fitness scores."""
        results = [("A", [], 0.0), ("B", [], 1.0)]
        data = analyze_fitness_distribution(results)
        self.assertAlmostEqual(data["fitness_std_dev"], 0.5)

    # Makes sure diagnostics are strictly read-only.
    def test_original_evaluation_results_are_not_modified(self):
        """Do not mutate names, genotypes, or recorded fitness scores."""
        results = [
            ("A", [54, 117, 3, 26], 1.0),
            ("B", [50, 78, 47, 25], 0.7283),
        ]
        before = deepcopy(results)
        analyze_fitness_distribution(results)
        self.assertEqual(results, before)


if __name__ == "__main__":
    unittest.main()
