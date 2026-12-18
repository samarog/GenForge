"""Tests for optional fitness-stagnation-controlled mutation intensity."""

import contextlib
import io
import random
import unittest
from unittest.mock import patch

from genforge import genetic_algorithm as ga
from genforge.__main__ import main
from genforge.adaptive_mutation import AdaptiveMutationController


class TestAdaptiveMutation(unittest.TestCase):
    """Protect game invariants, the default path, and adaptive thresholds."""

    # Isolate random draws so other test modules see the same generator state.
    def setUp(self):
        """Save the random state before starting each test."""
        self.previous_state = random.getstate()
        random.seed(20261218)

    # Restore the global generator after every unit test.
    def tearDown(self):
        """Avoid leaking test seeds into other evolutionary experiments."""
        random.setstate(self.previous_state)

    # The first observed generation should not immediately count as stagnant.
    def test_controller_starts_with_original_mutation_limit(self):
        """Use 15-point mutation before the first stagnation threshold."""
        controller = AdaptiveMutationController()
        self.assertEqual(controller.observe(0.7), 15)
        self.assertEqual(controller.stagnant_generations, 0)
        self.assertEqual(controller.observe(0.7), 15)
        self.assertEqual(controller.stagnant_generations, 1)

    # Exactly five stagnant transitions trigger the first exploration level.
    def test_first_threshold_raises_limit_to_25(self):
        """Increase the mutation ceiling at five non-improving generations."""
        controller = AdaptiveMutationController()
        controller.observe(0.7)
        limits = [controller.observe(0.7) for _ in range(5)]
        self.assertEqual(limits, [15, 15, 15, 15, 25])

    # Ten stagnant transitions should activate the second exploration level.
    def test_second_threshold_raises_limit_to_45(self):
        """Use the larger mutation ceiling after ten stagnant generations."""
        controller = AdaptiveMutationController()
        controller.observe(0.7)
        limits = [controller.observe(0.7) for _ in range(10)]
        self.assertEqual(limits[4], 25)
        self.assertEqual(limits[9], 45)
        self.assertEqual(controller.stagnant_generations, 10)

    # Reset exploration when the fitness ranking actually improves.
    def test_improvement_resets_stagnation(self):
        """Return to 15 points when a better solution is discovered."""
        controller = AdaptiveMutationController()
        controller.observe(0.6)
        for _ in range(10):
            controller.observe(0.6)
        self.assertEqual(controller.observe(0.61), 15)
        self.assertEqual(controller.best_fitness, 0.61)
        self.assertEqual(controller.stagnant_generations, 0)

    # A perfect solution is already optimal under the existing fitness formula.
    def test_optimal_score_never_triggers_adaptation(self):
        """Keep the normal limit after fitness 1.0 is found."""
        controller = AdaptiveMutationController()
        controller.observe(0.7283)
        for _ in range(12):
            controller.observe(0.7283)
        self.assertEqual(controller.observe(1.0), 15)
        for _ in range(25):
            self.assertEqual(controller.observe(1.0), 15)
        self.assertEqual(controller.stagnant_generations, 0)

    # Incorrect measurements must not be accepted as legitimate fitness scores.
    def test_invalid_fitness_values_are_rejected(self):
        """Reject non-finite, out-of-range, or non-numeric fitness values."""
        for score in (-0.1, 1.01, float("nan"), float("inf"), True, "0.7"):
            with self.subTest(score=score):
                with self.assertRaises(ValueError):
                    AdaptiveMutationController().observe(score)

    # Elitism means the best fitness from one generation cannot decrease.
    def test_decreasing_best_fitness_is_rejected(self):
        """Reject an inconsistent sequence of generation-best scores."""
        controller = AdaptiveMutationController()
        controller.observe(0.8)
        with self.assertRaises(ValueError):
            controller.observe(0.7)

    # Invalid settings should fail at controller creation, not after a run.
    def test_invalid_controller_configuration_is_rejected(self):
        """Validate increasing positive thresholds and mutation limits."""
        invalid_options = (
            {"base_limit": 0},
            {"first_threshold": 10, "second_threshold": 10},
            {"first_threshold": 11, "second_threshold": 10},
            {"first_limit": 10},
            {"second_limit": 20},
            {"first_limit": True},
        )
        for options in invalid_options:
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    AdaptiveMutationController(**options)

    # New optional mutation arguments must validate before touching genes.
    def test_invalid_mutation_limits_are_rejected(self):
        """Reject zero, negative, boolean, and floating-point limits."""
        for invalid in (0, -1, 10.0, True):
            with self.subTest(limit=invalid):
                with self.assertRaises(ValueError):
                    ga.mutate([80, 40, 40, 40], max_mutation=invalid)
                with self.assertRaises(ValueError):
                    ga.next_generation([], mutation_limit=invalid)

    # Retain exactly the original mutation cap when no option is supplied.
    def test_mutation_default_caps_transfer_at_15(self):
        """Pass the historical [1, 15] interval to the random sampler."""
        with patch.object(ga.random, "sample", return_value=[2, 1]):
            with patch.object(ga.random, "randint", return_value=15) as randint:
                child = ga.mutate([50, 78, 47, 25])
        randint.assert_called_once_with(1, 15)
        self.assertEqual(child, [50, 93, 32, 25])

    # Adaptation must allow a larger transfer when sufficient points exist.
    def test_adaptive_mutation_can_transfer_45_points(self):
        """Move 45 points legally without changing the source genotype."""
        parent = [50, 78, 47, 25]
        with patch.object(ga.random, "sample", return_value=[2, 1]):
            with patch.object(ga.random, "randint", return_value=45) as randint:
                child = ga.mutate(parent, max_mutation=45)
        randint.assert_called_once_with(1, 45)
        self.assertEqual(child, [50, 123, 2, 25])
        self.assertEqual(parent, [50, 78, 47, 25])
        self.assertEqual(sum(child), 200)
        self.assertGreaterEqual(child[2], ga.MIN_DEFENSE)

    # The source attribute's minimum still overrides an enlarged limit.
    def test_adaptive_mutation_never_violates_donor_minimum(self):
        """Restrict transfer size to the points the donor can spare."""
        with patch.object(ga.random, "sample", return_value=[2, 1]):
            with patch.object(ga.random, "randint", return_value=10) as randint:
                child = ga.mutate([50, 130, 11, 9], max_mutation=45)
        randint.assert_called_once_with(1, 10)
        self.assertEqual(child, [50, 140, 1, 9])

    # The baseline path must still call mutate with one positional argument.
    def test_default_generation_preserves_original_mutation_signature(self):
        """Avoid modifying old callers and previous crossover tests."""
        results = [(str(i), [80, 40, 40, 40], i / 100) for i in range(30)]
        with patch.object(ga, "mutate", side_effect=lambda genes: genes.copy()) as mutation:
            population = ga.next_generation(results)
        self.assertEqual(len(population), 30)
        self.assertEqual(mutation.call_count, 28)
        self.assertTrue(all(not call.kwargs for call in mutation.call_args_list))

    # Adaptive generation must forward the higher limit to all offspring.
    def test_adaptive_generation_passes_new_limit_to_mutation(self):
        """Apply a 45-point ceiling to each non-elite descendant."""
        results = [(str(i), [80, 40, 40, 40], i / 100) for i in range(30)]
        with patch.object(ga, "mutate", side_effect=lambda genes, max_mutation: genes.copy()) as mutation:
            population = ga.next_generation(results, mutation_limit=45)
        self.assertEqual(len(population), 30)
        self.assertEqual(mutation.call_count, 28)
        self.assertTrue(all(call.kwargs == {"max_mutation": 45} for call in mutation.call_args_list))

    # Check that the CLI records adaptation only when explicitly selected.
    def test_cli_exports_adaptive_diagnostics_without_altering_fitness(self):
        """Export 51 generation records with optional mutation metadata."""
        with patch("genforge.__main__.export_results", return_value="mock.json") as export:
            with contextlib.redirect_stdout(io.StringIO()) as output:
                main(["--adaptive-mutation", "--seed", "42"])
        kwargs = export.call_args.kwargs
        self.assertEqual(len(kwargs["generations"]), ga.GENERATIONS + 1)
        self.assertTrue(kwargs["parameters"]["adaptive_mutation"]["enabled"])
        self.assertIn("adaptive_mutation", kwargs["generations"][0])
        self.assertIn("Mutation max:", output.getvalue())
        self.assertEqual(kwargs["parameters"]["max_mutation"], 15)

    # The default command must not gain adaptive fields or output columns.
    def test_cli_original_mode_has_no_adaptive_metadata(self):
        """Keep the original output schema when adaptation is disabled."""
        with patch("genforge.__main__.export_results", return_value="mock.json") as export:
            with contextlib.redirect_stdout(io.StringIO()) as output:
                main(["--seed", "42"])
        kwargs = export.call_args.kwargs
        self.assertNotIn("adaptive_mutation", kwargs["parameters"])
        self.assertTrue(all("adaptive_mutation" not in item for item in kwargs["generations"]))
        self.assertNotIn("Mutation max:", output.getvalue())


if __name__ == "__main__":
    unittest.main()
