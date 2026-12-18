"""Tests for the independent, seed-paired adaptive mutation benchmark."""

import csv
import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from genforge import genetic_algorithm as ga
from genforge import benchmark_adaptive_mutation as benchmark
from genforge.benchmark_crossover import run_single as previous_run_single
from genforge.benchmark_crossover import STRATEGIES as PREVIOUS_STRATEGIES


class TestBenchmarkAdaptiveMutation(unittest.TestCase):
    """Verify genetic comparability, adaptive operation, and independent outputs."""

    # Keep every test independent of the global random state.
    def setUp(self):
        """Capture the random generator state before experiments."""
        self.previous_state = random.getstate()

    # Restore the state even when assertions fail.
    def tearDown(self):
        """Prevent benchmark experiments from affecting unrelated tests."""
        random.setstate(self.previous_state)

    # Each mode must use the exact game population and combat budget.
    def test_generation_budget_is_unchanged(self):
        """Evaluate 51 populations with 30 candidates per strategy."""
        result = benchmark.run_single(2, benchmark.STRATEGIES[0])
        self.assertEqual(len(result["best_evolution"]), ga.GENERATIONS + 1)
        self.assertEqual(len(result["mutation_limit_evolution"]), ga.GENERATIONS + 1)
        self.assertEqual(sum(result["final_best_genotype"]), 200)
        self.assertTrue(0 <= result["final_best_fitness"] <= 1)
        self.assertEqual(result["maximum_mutation_limit_used"], ga.MAX_MUTATION)

    # A controlled seed must start all four algorithms with identical genes.
    def test_identical_seed_has_identical_start_population(self):
        """Use exactly the same population fingerprint for paired runs."""
        initial_population_ids = {
            benchmark.run_single(9, strategy)["initial_population_sha256"]
            for strategy in benchmark.STRATEGIES
        }
        self.assertEqual(len(initial_population_ids), 1)

    # Fitness is deterministic for the same genotype and genetic random stream.
    def test_seed_reproduces_adaptive_history(self):
        """Reproduce the scores and mutation limit evolution for the same seed."""
        first = benchmark.run_single(13, benchmark.STRATEGIES[2])
        second = benchmark.run_single(13, benchmark.STRATEGIES[2])
        self.assertEqual(first["best_evolution"], second["best_evolution"])
        self.assertEqual(first["mutation_limit_evolution"], second["mutation_limit_evolution"])
        self.assertEqual(first["final_best_genotype"], second["final_best_genotype"])

    # The experimental runner must not modify the caller's random context.
    def test_random_state_is_restored(self):
        """Restore Python's global random state after each benchmark run."""
        random.seed(818)
        before = random.getstate()
        benchmark.run_single(6, benchmark.STRATEGIES[3])
        self.assertEqual(random.getstate(), before)

    # Confirm that this new benchmark truly preserves the previous experiments.
    def test_baseline_and_crossover_match_phase_three(self):
        """Match prior original and 60%-crossover fitness curves exactly."""
        for new_strategy, old_strategy in zip(
            benchmark.STRATEGIES[:2], PREVIOUS_STRATEGIES[:2]
        ):
            with self.subTest(strategy=new_strategy.name):
                current = benchmark.run_single(18, new_strategy)
                previous = previous_run_single(18, old_strategy)
                self.assertEqual(current["best_evolution"], previous["best_evolution"])
                self.assertEqual(current["final_best_genotype"], previous["final_best_genotype"])

    # The limit must reach the genetic operator, not merely appear in a report.
    def test_adaptive_limit_is_passed_to_real_mutations(self):
        """Forward the controller's limit to every non-elite generation."""
        with (
            patch.object(benchmark.AdaptiveMutationController, "observe", return_value=45),
            patch.object(ga, "next_generation", wraps=ga.next_generation) as generation,
        ):
            result = benchmark.run_single(8, benchmark.STRATEGIES[2])
        self.assertEqual(generation.call_count, ga.GENERATIONS)
        self.assertTrue(all(call.kwargs["mutation_limit"] == 45 for call in generation.call_args_list))
        self.assertEqual(result["transitions_with_45_point_limit"], ga.GENERATIONS)
        self.assertEqual(result["maximum_mutation_limit_used"], 45)

    # Test the combined operator path without editing the existing GA module.
    def test_combined_strategy_passes_both_operators(self):
        """Enable 60% crossover and adaptive mutation in the same transition."""
        with patch.object(ga, "next_generation", wraps=ga.next_generation) as generation:
            benchmark.run_single(4, benchmark.STRATEGIES[3])
        self.assertEqual(generation.call_count, ga.GENERATIONS)
        self.assertTrue(all(call.kwargs["use_crossover"] for call in generation.call_args_list))
        self.assertTrue(all(call.kwargs["crossover_rate"] == 0.6 for call in generation.call_args_list))
        self.assertTrue(all("mutation_limit" in call.kwargs for call in generation.call_args_list))

    # Reject malformed seed collections before spending time simulating battles.
    def test_invalid_seeds_are_rejected(self):
        """Reject negative, duplicated, empty, boolean and fractional seeds."""
        for bad_seeds in ([], [0, 0], [-1], [True], [1.5]):
            with self.subTest(seeds=bad_seeds):
                with self.assertRaises(ValueError):
                    benchmark.run_benchmark(bad_seeds)

    # Invalid strategies should not consume random numbers or create output.
    def test_invalid_strategy_is_rejected(self):
        """Reject unsupported strategy instances and invalid seed values."""
        with self.assertRaises(ValueError):
            benchmark.run_single(1, "adaptive_mutation")
        with self.assertRaises(ValueError):
            benchmark.run_single(-1, benchmark.STRATEGIES[0])
        with self.assertRaises(ValueError):
            benchmark.run_single(True, benchmark.STRATEGIES[0])

    # Paired comparisons must account for every seed, not omit tied runs.
    def test_complete_paired_results_and_battle_budget(self):
        """Produce 4 matched strategies with 1,530 fights each per seed."""
        runs, summary, evolution = benchmark.run_benchmark([0, 1])
        self.assertEqual(len(runs), 8)
        self.assertEqual(len(evolution), 4 * (ga.GENERATIONS + 1))
        self.assertEqual(summary["parameters"]["battles_per_run"], 1530)
        self.assertEqual(summary["parameters"]["total_battles"], 8 * 1530)
        for name, comparison in summary["paired_comparisons"].items():
            with self.subTest(strategy=name):
                self.assertEqual(
                    comparison["better_seeds"] + comparison["equal_seeds"]
                    + comparison["worse_seeds"], 2,
                )
                self.assertEqual(
                    comparison["new_perfect_runs"] - comparison["lost_perfect_runs"],
                    comparison["change_in_perfect_runs"],
                )

    # Save experimental evidence without touching normal GenForge JSON files.
    def test_exports_are_isolated_and_machine_readable(self):
        """Create CSV and JSON files in a dedicated benchmark directory."""
        runs, summary, evolution = benchmark.run_benchmark([3])
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "benchmark"
            benchmark.export_benchmark(runs, summary, evolution, destination)
            with (destination / "per_run.csv").open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            with (destination / "evolution.csv").open(encoding="utf-8", newline="") as handle:
                history = list(csv.DictReader(handle))
            with (destination / "summary.json").open(encoding="utf-8") as handle:
                exported = json.load(handle)
            self.assertEqual(len(rows), 4)
            self.assertEqual(len(history), 4 * 51)
            self.assertEqual(exported["parameters"]["total_battles"], 4 * 1530)
            self.assertEqual(rows[0]["strategy"], "original")
            self.assertEqual(json.loads(rows[0]["final_best_genotype"]).__len__(), 4)

    # Prevent silent use of incomplete subsets when comparing paired seeds.
    def test_missing_paired_seeds_are_rejected(self):
        """Reject strategy summaries computed from unequal seed sets."""
        runs, _, _ = benchmark.run_benchmark([10])
        incomplete = [run for run in runs if run["strategy"] != "adaptive_mutation"]
        with self.assertRaises(ValueError):
            benchmark.summarize_runs(incomplete)
