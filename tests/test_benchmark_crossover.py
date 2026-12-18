"""Tests for the independent, seed-paired GenForge crossover benchmark."""

import csv
import json
import random
import tempfile
import unittest
from pathlib import Path

from genforge import genetic_algorithm as ga
from genforge.benchmark_crossover import (
    STRATEGIES,
    export_benchmark,
    run_benchmark,
    run_single,
    summarize_runs,
)


class TestBenchmarkCrossover(unittest.TestCase):
    """Verify repeatability, fairness, metrics, and non-destructive outputs."""

    # Keep global random state isolated from every benchmark test.
    def setUp(self):
        """Save the caller's random state before using seeded experiments."""
        self.saved_random_state = random.getstate()

    # Restore the original random state even after a failing test.
    def tearDown(self):
        """Prevent benchmark tests from changing other tests' randomness."""
        random.setstate(self.saved_random_state)

    # Ensure every experiment still performs the original 51 generations.
    def test_single_run_preserves_generation_budget(self):
        """Evaluate 51 populations and return bounded fitness metrics."""
        result = run_single(5, STRATEGIES[0])
        self.assertEqual(len(result["best_evolution"]), ga.GENERATIONS + 1)
        self.assertEqual(len(result["average_evolution"]), ga.GENERATIONS + 1)
        self.assertGreaterEqual(result["final_best_fitness"], 0.0)
        self.assertLessEqual(result["final_best_fitness"], 1.0)
        self.assertEqual(sum(result["final_best_genotype"]), 200)
        self.assertGreaterEqual(result["final_unique_fitness_4dp"], 1)
        self.assertLessEqual(result["final_unique_fitness_4dp"], ga.POPULATION_SIZE)

    # Prove that a seed fixes the actual genetic experiment, not elapsed time.
    def test_same_seed_reproduces_the_same_fitness_history(self):
        """Obtain matching scores when the strategy and seed are unchanged."""
        first = run_single(7, STRATEGIES[1])
        second = run_single(7, STRATEGIES[1])
        self.assertEqual(first["initial_population_sha256"], second["initial_population_sha256"])
        self.assertEqual(first["best_evolution"], second["best_evolution"])
        self.assertEqual(first["final_best_genotype"], second["final_best_genotype"])

    # Each strategy must see the same G00 population when using one seed.
    def test_equal_seed_creates_equal_initial_populations(self):
        """Start original and crossover modes from identical candidates."""
        initial_signatures = {
            run_single(11, strategy)["initial_population_sha256"]
            for strategy in STRATEGIES
        }
        self.assertEqual(len(initial_signatures), 1)

    # Avoid changing global random state after benchmark orchestration.
    def test_single_run_restores_global_random_state(self):
        """Return the caller's random generator to its original state."""
        random.seed(911)
        before = random.getstate()
        run_single(14, STRATEGIES[0])
        self.assertEqual(random.getstate(), before)

    # Confirm the complete benchmark uses three strategies for each seed.
    def test_benchmark_generates_balanced_paired_runs(self):
        """Include original, 60% crossover, and 80% crossover equally."""
        runs, summary, evolution = run_benchmark([0, 1])
        self.assertEqual(len(runs), 6)
        self.assertEqual(summary["parameters"]["battles_per_run"], 1530)
        self.assertEqual(summary["parameters"]["total_battles"], 6 * 1530)
        self.assertEqual(len(evolution), 3 * 51)
        for strategy in STRATEGIES:
            self.assertEqual(summary["strategies"][strategy.name]["runs"], 2)
        for seed in (0, 1):
            signatures = {
                run["initial_population_sha256"]
                for run in runs if run["seed"] == seed
            }
            self.assertEqual(len(signatures), 1)

    # Distinguish invalid inputs from legitimate seeds and strategies.
    def test_invalid_seeds_are_rejected(self):
        """Reject negative, duplicate, empty, and non-integer seeds."""
        for invalid in ([], [0, 0], [-1], [True], [0.5]):
            with self.subTest(seeds=invalid):
                with self.assertRaises(ValueError):
                    run_benchmark(invalid)

    # Make the final CSV and JSON files independent from normal run outputs.
    def test_benchmark_exports_complete_evidence(self):
        """Write reproducible summary and per-run CSV files in a new folder."""
        runs, summary, evolution = run_benchmark([3])
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "benchmark"
            export_benchmark(runs, summary, evolution, destination)
            self.assertTrue((destination / "summary.json").exists())
            self.assertTrue((destination / "per_run.csv").exists())
            self.assertTrue((destination / "evolution.csv").exists())
            with (destination / "per_run.csv").open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 3)
            with (destination / "summary.json").open(encoding="utf-8") as handle:
                loaded = json.load(handle)
            self.assertEqual(loaded["parameters"]["total_battles"], 4590)
            self.assertIn("paired_comparisons", loaded)

    # Report paired improvements without claiming one method always wins.
    def test_paired_comparisons_partition_all_seeds(self):
        """Classify each crossover seed as better, equal, or worse."""
        runs, _, _ = run_benchmark([21, 22])
        summary, _ = summarize_runs(runs)
        for strategy in STRATEGIES[1:]:
            values = summary["paired_comparisons"][strategy.name]
            self.assertEqual(
                values["better_seeds"] + values["equal_seeds"] + values["worse_seeds"],
                2,
            )


if __name__ == "__main__":
    unittest.main()
