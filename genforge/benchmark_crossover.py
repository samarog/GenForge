"""Compare the original GenForge search with optional crossover strategies.

This module only orchestrates existing functions: the combat and fitness
implementations are unchanged, and each configuration evaluates 1,530 fights.
"""

import argparse
import csv
import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median
from time import perf_counter
from unittest.mock import patch

from . import genetic_algorithm as ga
from .fitness_diagnostics import analyze_fitness_distribution


@dataclass(frozen=True)
class Strategy:
    """Describe a genetic configuration without changing game mechanics."""

    name: str
    use_crossover: bool
    crossover_rate: float


STRATEGIES = (
    Strategy("original", False, 0.0),
    Strategy("crossover_60", True, 0.6),
    Strategy("crossover_80", True, 0.8),
)


# Persist enough information to inspect each seed independently.
RUN_COLUMNS = (
    "seed", "strategy", "crossover_rate", "initial_population_sha256",
    "final_best_fitness", "final_best_genotype", "first_perfect_generation",
    "final_average_fitness", "final_unique_genotypes",
    "final_unique_fitness_4dp", "final_victory_percentage", "elapsed_seconds",
)


# Keep the original program's random state unchanged after each benchmark run.
def run_single(seed: int, strategy: Strategy) -> dict:
    """Run 51 generations for one seed and one genetic strategy.

    All modes start with the same population for a given seed. Character names
    are fixed only during benchmarking, because names do not affect combat;
    removing their random draws makes the random experiment easier to inspect.

    Args:
        seed: Non-negative integer used for reproducibility.
        strategy: One of the genetic configurations being compared.

    Returns:
        Per-run metrics plus generation-by-generation histories.
    """
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if not isinstance(strategy, Strategy):
        raise TypeError("strategy must be a Strategy instance")
    if not 0.0 <= strategy.crossover_rate <= 1.0:
        raise ValueError("crossover_rate must be between 0 and 1")

    old_random_state = random.getstate()
    started_at = perf_counter()
    try:
        random.seed(seed)

        # Fix only cosmetic hero names; the original fitness and battle code run.
        with patch.object(ga.Halfling, "generate", return_value="BenchmarkHero"):
            population = ga.batch_generator(ga.POPULATION_SIZE)
            initial_fingerprint = hashlib.sha256(
                json.dumps(population, separators=(",", ":")).encode("ascii")
            ).hexdigest()

            best_evolution = []
            average_evolution = []
            genotype_diversity_evolution = []
            fitness_diversity_evolution = []
            victory_evolution = []
            first_perfect_generation = None
            final_best_genotype = None

            # Evaluate exactly 51 populations; never create an unused G51.
            for generation in range(ga.GENERATIONS + 1):
                results = ga.evaluate_population(population)
                best = max(results, key=lambda item: item[2])
                diagnostics = analyze_fitness_distribution(results)
                average = mean(item[2] for item in results)
                unique_genotypes = len({tuple(genes) for genes in population})

                best_evolution.append(best[2])
                average_evolution.append(average)
                genotype_diversity_evolution.append(unique_genotypes)
                fitness_diversity_evolution.append(diagnostics["unique_fitness_4dp"])
                victory_evolution.append(diagnostics["victory_percentage"])
                final_best_genotype = best[1].copy()

                # A perfect one-turn win has a score of exactly 1 under this fitness.
                if best[2] >= 1.0 and first_perfect_generation is None:
                    first_perfect_generation = generation

                if generation < ga.GENERATIONS:
                    population = ga.next_generation(
                        results,
                        use_crossover=strategy.use_crossover,
                        crossover_rate=strategy.crossover_rate,
                    )

        elapsed_seconds = perf_counter() - started_at
        return {
            "seed": seed,
            "strategy": strategy.name,
            "crossover_rate": strategy.crossover_rate,
            "initial_population_sha256": initial_fingerprint,
            "final_best_fitness": best_evolution[-1],
            "final_best_genotype": final_best_genotype,
            "first_perfect_generation": first_perfect_generation,
            "final_average_fitness": average_evolution[-1],
            "final_unique_genotypes": genotype_diversity_evolution[-1],
            "final_unique_fitness_4dp": fitness_diversity_evolution[-1],
            "final_victory_percentage": victory_evolution[-1],
            "elapsed_seconds": elapsed_seconds,
            "best_evolution": best_evolution,
            "average_evolution": average_evolution,
            "genotype_diversity_evolution": genotype_diversity_evolution,
            "fitness_diversity_evolution": fitness_diversity_evolution,
            "victory_evolution": victory_evolution,
        }
    finally:
        random.setstate(old_random_state)


# Aggregate the same measurements for every strategy, not just one seed.
def summarize_runs(runs: list[dict]) -> dict:
    """Compute strategy summaries, evolution curves, and paired comparisons."""
    if not runs:
        raise ValueError("runs cannot be empty")

    summaries = {}
    evolution = []
    for strategy in STRATEGIES:
        group = [run for run in runs if run["strategy"] == strategy.name]
        if not group:
            raise ValueError(f"Missing benchmark runs for {strategy.name}")

        perfect = [run for run in group if run["first_perfect_generation"] is not None]
        scores = [run["final_best_fitness"] for run in group]
        summaries[strategy.name] = {
            "runs": len(group),
            "mean_final_best_fitness": mean(scores),
            "median_final_best_fitness": median(scores),
            "perfect_runs": len(perfect),
            "perfect_percentage": 100 * len(perfect) / len(group),
            # This conditional average includes only runs that achieved 1.0.
            "mean_first_perfect_generation_among_successes": (
                mean(run["first_perfect_generation"] for run in perfect)
                if perfect else None
            ),
            "mean_final_average_fitness": mean(run["final_average_fitness"] for run in group),
            "mean_final_unique_genotypes": mean(run["final_unique_genotypes"] for run in group),
            "mean_final_unique_fitness_4dp": mean(run["final_unique_fitness_4dp"] for run in group),
            "mean_final_victory_percentage": mean(run["final_victory_percentage"] for run in group),
            "mean_elapsed_seconds": mean(run["elapsed_seconds"] for run in group),
        }

        # Averages are calculated per generation across the same group of seeds.
        for generation in range(ga.GENERATIONS + 1):
            evolution.append({
                "strategy": strategy.name,
                "generation": generation,
                "mean_best_fitness": mean(run["best_evolution"][generation] for run in group),
                "mean_average_fitness": mean(run["average_evolution"][generation] for run in group),
                "mean_unique_genotypes": mean(run["genotype_diversity_evolution"][generation] for run in group),
                "mean_unique_fitness_4dp": mean(run["fitness_diversity_evolution"][generation] for run in group),
                "mean_victory_percentage": mean(run["victory_evolution"][generation] for run in group),
                "cumulative_perfect_percentage": 100 * sum(
                    run["first_perfect_generation"] is not None
                    and run["first_perfect_generation"] <= generation
                    for run in group
                ) / len(group),
            })

    # Compare outcomes seed by seed (paired design), not independent samples.
    by_strategy = {
        name: {run["seed"]: run for run in runs if run["strategy"] == name}
        for name in summaries
    }
    baseline = by_strategy["original"]
    comparisons = {}
    for strategy in STRATEGIES[1:]:
        candidate = by_strategy[strategy.name]
        if set(candidate) != set(baseline):
            raise ValueError("Every strategy must use the same set of seeds")
        differences = [
            candidate[seed]["final_best_fitness"] - baseline[seed]["final_best_fitness"]
            for seed in sorted(baseline)
        ]
        comparisons[strategy.name] = {
            "mean_paired_fitness_difference": mean(differences),
            "better_seeds": sum(value > 1e-12 for value in differences),
            "equal_seeds": sum(abs(value) <= 1e-12 for value in differences),
            "worse_seeds": sum(value < -1e-12 for value in differences),
            "change_in_perfect_runs": (
                summaries[strategy.name]["perfect_runs"] - summaries["original"]["perfect_runs"]
            ),
        }

    return {"strategies": summaries, "paired_comparisons": comparisons}, evolution


# Run all three modes from the same initial conditions for each seed.
def run_benchmark(seeds: list[int]) -> tuple[list[dict], dict, list[dict]]:
    """Execute a balanced three-strategy experiment with paired seeds."""
    if not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("At least one unique seed is required")
    if any(type(seed) is not int or seed < 0 for seed in seeds):
        raise ValueError("Every seed must be a non-negative integer")

    runs = []
    for seed in seeds:
        for strategy in STRATEGIES:
            current = run_single(seed, strategy)
            runs.append(current)

        # A matching seed must create an exactly matching G00 across modes.
        signatures = {run["initial_population_sha256"] for run in runs[-3:]}
        if len(signatures) != 1:
            raise AssertionError("Initial populations differ across configurations")

    summary, evolution = summarize_runs(runs)
    summary["parameters"] = {
        "seed_count": len(seeds),
        "seeds": seeds,
        "population_size": ga.POPULATION_SIZE,
        "generations_evaluated": ga.GENERATIONS + 1,
        "battles_per_run": ga.POPULATION_SIZE * (ga.GENERATIONS + 1),
        "total_battles": len(runs) * ga.POPULATION_SIZE * (ga.GENERATIONS + 1),
        "opponent": [75, 60, 40, 25],
        "hero_names_fixed_for_benchmark": True,
    }
    return runs, summary, evolution


# Export the benchmark separately; never overwrite the program's main JSON.
def export_benchmark(
    runs: list[dict], summary: dict, evolution: list[dict], output_dir: Path,
) -> None:
    """Save human-readable per-run CSV, evolution CSV, and summary JSON."""
    output_dir.mkdir(parents=True, exist_ok=True)

    with (output_dir / "per_run.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RUN_COLUMNS)
        writer.writeheader()
        for run in runs:
            writer.writerow({
                key: json.dumps(run[key]) if key == "final_best_genotype" else run[key]
                for key in RUN_COLUMNS
            })

    fields = list(evolution[0])
    with (output_dir / "evolution.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(evolution)

    with (output_dir / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)


# Render charts only when the optional charts dependency is installed.
def export_charts(evolution: list[dict], output_dir: Path) -> None:
    """Plot mean best fitness and cumulative perfect-run percentage."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise RuntimeError('Install charts with: python -m pip install -e ".[charts]"') from error

    for metric, title, filename, ylabel in (
        ("mean_best_fitness", "Mean best fitness across seeds", "mean_best_fitness.png", "Mean best fitness"),
        ("cumulative_perfect_percentage", "Runs reaching fitness 1.0", "perfect_runs.png", "Perfect runs (%)"),
    ):
        fig, ax = plt.subplots(figsize=(9, 5))
        for strategy in STRATEGIES:
            group = [row for row in evolution if row["strategy"] == strategy.name]
            ax.plot([row["generation"] for row in group], [row[metric] for row in group], label=strategy.name)
        ax.set(title=title, xlabel="Generation", ylabel=ylabel)
        ax.legend()
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        fig.savefig(output_dir / filename, dpi=160)
        plt.close(fig)


# Keep the benchmark independent of the existing python -m genforge command.
def main(argv: list[str] | None = None) -> None:
    """Run the comparative experiment and export independent evidence files."""
    parser = argparse.ArgumentParser(description="GenForge crossover benchmark")
    parser.add_argument("--seeds", type=int, default=100, help="Number of consecutive seeds (default: 100).")
    parser.add_argument("--start-seed", type=int, default=0, help="First seed (default: 0).")
    parser.add_argument("--output", type=Path, default=Path("runs/crossover_benchmark"), help="Output directory.")
    parser.add_argument("--charts", action="store_true", help="Generate two comparison PNG charts.")
    args = parser.parse_args(argv)
    if args.seeds < 1 or args.start_seed < 0:
        parser.error("--seeds must be positive and --start-seed must be non-negative")

    seeds = list(range(args.start_seed, args.start_seed + args.seeds))
    runs, summary, evolution = run_benchmark(seeds)
    export_benchmark(runs, summary, evolution, args.output)
    if args.charts:
        export_charts(evolution, args.output)

    for strategy in STRATEGIES:
        value = summary["strategies"][strategy.name]
        print(
            f"{strategy.name:14s} | Mean best: {value['mean_final_best_fitness']:.4f} | "
            f"Perfect: {value['perfect_runs']}/{value['runs']} | "
            f"Mean final unique fitness: {value['mean_final_unique_fitness_4dp']:.2f}"
        )
    for name, result in summary["paired_comparisons"].items():
        print(
            f"{name} vs original | Paired Δ fitness: {result['mean_paired_fitness_difference']:+.4f} | "
            f"Better/equal/worse seeds: {result['better_seeds']}/"
            f"{result['equal_seeds']}/{result['worse_seeds']}"
        )
    print(f"Benchmark files exported to: {args.output}")


if __name__ == "__main__":
    main()
