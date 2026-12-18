"""Benchmark optional adaptive mutation against the original GenForge search.

The benchmark orchestrates the existing genetic operators, battle simulator,
and fitness evaluator. It never changes the game's mechanics or scores.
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
from .adaptive_mutation import AdaptiveMutationController
from .fitness_diagnostics import analyze_fitness_distribution


@dataclass(frozen=True)
class Strategy:
    """Represent one independently selectable genetic search configuration."""

    name: str
    use_crossover: bool
    crossover_rate: float
    adaptive_mutation: bool


# Compare each operator independently and in combination with the same seeds.
STRATEGIES = (
    Strategy("original", False, 0.0, False),
    Strategy("crossover_60", True, 0.6, False),
    Strategy("adaptive_mutation", False, 0.0, True),
    Strategy("crossover_60_adaptive", True, 0.6, True),
)


# A complete per-seed record is useful when discussing outliers and regressions.
RUN_COLUMNS = (
    "seed", "strategy", "crossover_rate", "adaptive_mutation",
    "initial_population_sha256", "final_best_fitness", "final_best_genotype",
    "first_perfect_generation", "final_average_fitness",
    "final_unique_genotypes", "final_unique_fitness_4dp",
    "final_victory_percentage", "transitions_with_25_point_limit",
    "transitions_with_45_point_limit", "maximum_mutation_limit_used",
    "elapsed_seconds",
)


# Observe one complete evolutionary run without printing or exporting game JSON.
def run_single(seed: int, strategy: Strategy) -> dict:
    """Evaluate 51 generations for one seed and one genetic strategy.

    The same seed yields the same initial population across all strategies.
    Only cosmetic name generation is mocked; all actual combats and fitness
    calculations use the project's unchanged production implementations.
    The global random generator's state is restored after the experiment.

    Args:
        seed: Non-negative integer used to initialize the random generator.
        strategy: Genetic configuration to evaluate.

    Returns:
        Per-run measurements and the evolution history for each metric.
    """
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    if strategy not in STRATEGIES:
        raise ValueError("strategy must be one of the benchmark configurations")

    previous_random_state = random.getstate()
    started_at = perf_counter()
    try:
        random.seed(seed)

        # Character names have no effect on fitness, but consume random draws.
        # A fixed name isolates genetic randomness, as in benchmark_crossover.
        with patch.object(ga.Halfling, "generate", return_value="BenchmarkHero"):
            population = ga.batch_generator(ga.POPULATION_SIZE)
            population_fingerprint = hashlib.sha256(
                json.dumps(population, separators=(",", ":")).encode("ascii")
            ).hexdigest()
            controller = AdaptiveMutationController() if strategy.adaptive_mutation else None

            best_evolution = []
            average_evolution = []
            genotype_diversity_evolution = []
            fitness_diversity_evolution = []
            victory_evolution = []
            mutation_limit_evolution = []
            first_perfect_generation = None
            final_best_genotype = None
            transitions_25 = 0
            transitions_45 = 0
            maximum_mutation_used = ga.MAX_MUTATION

            # The last evaluated generation is G50; there is no G51 transition.
            for generation in range(ga.GENERATIONS + 1):
                results = ga.evaluate_population(population)
                best = max(results, key=lambda individual: individual[2])
                diagnostics = analyze_fitness_distribution(results)
                mutation_limit = (
                    controller.observe(best[2])
                    if controller is not None else ga.MAX_MUTATION
                )

                best_evolution.append(best[2])
                average_evolution.append(mean(individual[2] for individual in results))
                genotype_diversity_evolution.append(
                    len({tuple(genes) for genes in population})
                )
                fitness_diversity_evolution.append(diagnostics["unique_fitness_4dp"])
                victory_evolution.append(diagnostics["victory_percentage"])
                mutation_limit_evolution.append(mutation_limit)
                final_best_genotype = best[1].copy()

                if best[2] >= 1.0 and first_perfect_generation is None:
                    first_perfect_generation = generation

                if generation < ga.GENERATIONS:
                    # Count only limits that are actually used in a transition.
                    if mutation_limit == 25:
                        transitions_25 += 1
                    elif mutation_limit == 45:
                        transitions_45 += 1
                    maximum_mutation_used = max(maximum_mutation_used, mutation_limit)

                    # Preserve the original call when no optional operator is used.
                    options = {}
                    if strategy.use_crossover:
                        options["use_crossover"] = True
                        options["crossover_rate"] = strategy.crossover_rate
                    if controller is not None:
                        options["mutation_limit"] = mutation_limit
                    population = ga.next_generation(results, **options)

        elapsed_seconds = perf_counter() - started_at
        return {
            "seed": seed,
            "strategy": strategy.name,
            "crossover_rate": strategy.crossover_rate,
            "adaptive_mutation": strategy.adaptive_mutation,
            "initial_population_sha256": population_fingerprint,
            "final_best_fitness": best_evolution[-1],
            "final_best_genotype": final_best_genotype,
            "first_perfect_generation": first_perfect_generation,
            "final_average_fitness": average_evolution[-1],
            "final_unique_genotypes": genotype_diversity_evolution[-1],
            "final_unique_fitness_4dp": fitness_diversity_evolution[-1],
            "final_victory_percentage": victory_evolution[-1],
            "transitions_with_25_point_limit": transitions_25,
            "transitions_with_45_point_limit": transitions_45,
            "maximum_mutation_limit_used": maximum_mutation_used,
            "elapsed_seconds": elapsed_seconds,
            "best_evolution": best_evolution,
            "average_evolution": average_evolution,
            "genotype_diversity_evolution": genotype_diversity_evolution,
            "fitness_diversity_evolution": fitness_diversity_evolution,
            "victory_evolution": victory_evolution,
            "mutation_limit_evolution": mutation_limit_evolution,
        }
    finally:
        random.setstate(previous_random_state)


# Use the same metrics for the control, each operator, and their combination.
def summarize_runs(runs: list[dict]) -> tuple[dict, list[dict]]:
    """Create strategy summaries, evolution curves, and paired comparisons."""
    if not runs:
        raise ValueError("runs cannot be empty")

    names = {strategy.name for strategy in STRATEGIES}
    if any(run["strategy"] not in names for run in runs):
        raise ValueError("Unexpected benchmark strategy")

    summaries = {}
    evolution = []
    by_strategy = {}
    for strategy in STRATEGIES:
        group = [run for run in runs if run["strategy"] == strategy.name]
        if not group:
            raise ValueError(f"Missing runs for {strategy.name}")
        by_seed = {run["seed"]: run for run in group}
        if len(by_seed) != len(group):
            raise ValueError(f"Duplicate seeds for {strategy.name}")
        by_strategy[strategy.name] = by_seed
        scores = [run["final_best_fitness"] for run in group]
        perfect = [run for run in group if run["first_perfect_generation"] is not None]
        summaries[strategy.name] = {
            "runs": len(group),
            "mean_final_best_fitness": mean(scores),
            "median_final_best_fitness": median(scores),
            "perfect_runs": len(perfect),
            "perfect_percentage": 100 * len(perfect) / len(group),
            # This average is conditional on finding an optimum; never treat it
            # as an unconditional speed comparison when success rates differ.
            "mean_first_perfect_generation_among_successes": (
                mean(run["first_perfect_generation"] for run in perfect)
                if perfect else None
            ),
            "mean_final_average_fitness": mean(
                run["final_average_fitness"] for run in group
            ),
            "mean_final_unique_genotypes": mean(
                run["final_unique_genotypes"] for run in group
            ),
            "mean_final_unique_fitness_4dp": mean(
                run["final_unique_fitness_4dp"] for run in group
            ),
            "mean_final_victory_percentage": mean(
                run["final_victory_percentage"] for run in group
            ),
            "mean_transitions_at_25": mean(
                run["transitions_with_25_point_limit"] for run in group
            ),
            "mean_transitions_at_45": mean(
                run["transitions_with_45_point_limit"] for run in group
            ),
            "mean_elapsed_seconds": mean(run["elapsed_seconds"] for run in group),
        }

        for generation in range(ga.GENERATIONS + 1):
            evolution.append({
                "strategy": strategy.name,
                "generation": generation,
                "mean_best_fitness": mean(run["best_evolution"][generation] for run in group),
                "mean_average_fitness": mean(run["average_evolution"][generation] for run in group),
                "mean_unique_genotypes": mean(
                    run["genotype_diversity_evolution"][generation] for run in group
                ),
                "mean_unique_fitness_4dp": mean(
                    run["fitness_diversity_evolution"][generation] for run in group
                ),
                "mean_victory_percentage": mean(
                    run["victory_evolution"][generation] for run in group
                ),
                "cumulative_perfect_percentage": 100 * sum(
                    run["first_perfect_generation"] is not None
                    and run["first_perfect_generation"] <= generation
                    for run in group
                ) / len(group),
            })

    baseline = by_strategy["original"]
    if any(set(group) != set(baseline) for group in by_strategy.values()):
        raise ValueError("Every strategy must use the same seeds")

    comparisons = {}
    for strategy in STRATEGIES[1:]:
        candidate = by_strategy[strategy.name]
        differences = [
            candidate[seed]["final_best_fitness"] - baseline[seed]["final_best_fitness"]
            for seed in sorted(baseline)
        ]
        comparisons[strategy.name] = {
            "mean_paired_fitness_difference": mean(differences),
            "better_seeds": sum(value > 1e-12 for value in differences),
            "equal_seeds": sum(abs(value) <= 1e-12 for value in differences),
            "worse_seeds": sum(value < -1e-12 for value in differences),
            "new_perfect_runs": sum(
                candidate[seed]["first_perfect_generation"] is not None
                and baseline[seed]["first_perfect_generation"] is None
                for seed in baseline
            ),
            "lost_perfect_runs": sum(
                candidate[seed]["first_perfect_generation"] is None
                and baseline[seed]["first_perfect_generation"] is not None
                for seed in baseline
            ),
            "change_in_perfect_runs": (
                summaries[strategy.name]["perfect_runs"]
                - summaries["original"]["perfect_runs"]
            ),
        }

    return {"strategies": summaries, "paired_comparisons": comparisons}, evolution


# Require all four methods to start from the exact same initial population.
def run_benchmark(seeds: list[int]) -> tuple[list[dict], dict, list[dict]]:
    """Execute a balanced four-strategy experiment with paired seeds."""
    if (
        not seeds
        or any(type(seed) is not int or seed < 0 for seed in seeds)
        or len(set(seeds)) != len(seeds)
    ):
        raise ValueError("Provide a non-empty list of unique non-negative integer seeds")

    runs = []
    for seed in seeds:
        paired_runs = [run_single(seed, strategy) for strategy in STRATEGIES]
        signatures = {run["initial_population_sha256"] for run in paired_runs}
        if len(signatures) != 1:
            raise AssertionError("Paired runs did not start with the same population")
        runs.extend(paired_runs)

    summary, evolution = summarize_runs(runs)
    summary["parameters"] = {
        "seeds": seeds,
        "seed_count": len(seeds),
        "population_size": ga.POPULATION_SIZE,
        "generations_evaluated": ga.GENERATIONS + 1,
        "transitions_per_run": ga.GENERATIONS,
        "battles_per_run": ga.POPULATION_SIZE * (ga.GENERATIONS + 1),
        "total_runs": len(runs),
        "total_battles": len(runs) * ga.POPULATION_SIZE * (ga.GENERATIONS + 1),
        "opponent": [75, 60, 40, 25],
        "hero_names_fixed_for_benchmark": True,
        "crossover_probability": 0.6,
        "adaptive_mutation_limits": [15, 25, 45],
        "adaptive_stagnation_thresholds": [5, 10],
        "strategies": [
            {
                "name": strategy.name,
                "use_crossover": strategy.use_crossover,
                "crossover_rate": strategy.crossover_rate,
                "adaptive_mutation": strategy.adaptive_mutation,
            }
            for strategy in STRATEGIES
        ],
    }
    return runs, summary, evolution


# Write comparison results to their own directory; never replace normal runs.
def export_benchmark(
    runs: list[dict], summary: dict, evolution: list[dict], output_dir: Path,
) -> None:
    """Export per-run CSV, generation curves, and a complete JSON summary."""
    if not runs or not evolution:
        raise ValueError("Benchmark runs and evolution records cannot be empty")
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "per_run.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=RUN_COLUMNS)
        writer.writeheader()
        for run in runs:
            writer.writerow({
                key: json.dumps(run[key]) if key == "final_best_genotype" else run[key]
                for key in RUN_COLUMNS
            })

    with (output_dir / "evolution.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(evolution[0]))
        writer.writeheader()
        writer.writerows(evolution)

    with (output_dir / "summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2, ensure_ascii=False)


# Charts are an optional visualization, never required for fitness evaluation.
def export_charts(evolution: list[dict], output_dir: Path) -> None:
    """Generate separate PNG charts for fitness, success, and diversity."""
    try:
        import matplotlib.pyplot as plt
    except ImportError as error:
        raise RuntimeError('Install charts with: python -m pip install -e ".[charts]"') from error

    output_dir.mkdir(parents=True, exist_ok=True)
    chart_specs = (
        ("mean_best_fitness", "Mean best fitness", "mean_best_fitness.png"),
        ("cumulative_perfect_percentage", "Runs reaching fitness 1.0 (%)", "perfect_runs.png"),
        ("mean_unique_fitness_4dp", "Mean distinct fitness scores (4 d.p.)", "fitness_diversity.png"),
    )
    for metric, ylabel, filename in chart_specs:
        fig, ax = plt.subplots(figsize=(9, 5))
        for strategy in STRATEGIES:
            series = [row for row in evolution if row["strategy"] == strategy.name]
            ax.plot(
                [row["generation"] for row in series],
                [row[metric] for row in series],
                label=strategy.name,
            )
        ax.set(title=ylabel, xlabel="Generation", ylabel=ylabel)
        ax.grid(True, alpha=0.25)
        ax.legend()
        fig.tight_layout()
        fig.savefig(output_dir / filename, dpi=160)
        plt.close(fig)


# The CLI works as a separate experiment, leaving python -m genforge untouched.
def main(argv: list[str] | None = None) -> None:
    """Run the four-strategy benchmark and save its reproducible evidence."""
    parser = argparse.ArgumentParser(description="GenForge adaptive mutation benchmark")
    parser.add_argument("--seeds", type=int, default=100, help="Number of paired seeds (default: 100).")
    parser.add_argument("--start-seed", type=int, default=0, help="First seed (default: 0).")
    parser.add_argument(
        "--output", type=Path, default=Path("runs/adaptive_mutation_benchmark"),
        help="Independent folder for all benchmark results.",
    )
    parser.add_argument("--charts", action="store_true", help="Create three PNG comparison charts.")
    args = parser.parse_args(argv)
    if args.seeds < 1 or args.start_seed < 0:
        parser.error("--seeds must be positive and --start-seed cannot be negative")

    runs, summary, evolution = run_benchmark(
        list(range(args.start_seed, args.start_seed + args.seeds))
    )
    export_benchmark(runs, summary, evolution, args.output)
    if args.charts:
        export_charts(evolution, args.output)

    for strategy in STRATEGIES:
        report = summary["strategies"][strategy.name]
        print(
            f"{strategy.name:22s} | Mean best: {report['mean_final_best_fitness']:.4f} | "
            f"Perfect: {report['perfect_runs']}/{report['runs']} | "
            f"Mean perfect G (successes): "
            f"{report['mean_first_perfect_generation_among_successes']}"
        )
    for strategy, comparison in summary["paired_comparisons"].items():
        print(
            f"{strategy} vs original | Paired Δ fitness: "
            f"{comparison['mean_paired_fitness_difference']:+.4f} | "
            f"Better/equal/worse: {comparison['better_seeds']}/"
            f"{comparison['equal_seeds']}/{comparison['worse_seeds']}"
        )
    print(f"Benchmark files exported to: {args.output}")


if __name__ == "__main__":
    main()
