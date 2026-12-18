"""Run an experiment and export its generation history."""

import argparse
import random

from .genetic_algorithm import (
    ELITE_SIZE,
    GENERATIONS,
    MAX_MUTATION,
    POPULATION_SIZE,
    batch_generator,
    evaluate_population,
    next_generation,
)
from .results_exporter import export_results
from .fitness_diagnostics import analyze_fitness_distribution


def main(argv: list[str] | None = None) -> None:
    """Run the original experiment or enable optional crossover for comparison."""
    # Keep the original algorithm as the default execution mode.
    parser = argparse.ArgumentParser(description="GenForge evolutionary experiment")
    parser.add_argument(
        "--crossover", action="store_true", help="Enable arithmetic crossover."
    )
    parser.add_argument(
        "--crossover-rate", type=float, default=0.8,
        help="Probability of crossover for each non-elite descendant (default: 0.8).",
    )
    parser.add_argument(
        "--seed", type=int, default=None,
        help="Fix the random seed for a reproducible experiment.",
    )
    args = parser.parse_args(argv)

    # Invalid probabilities should fail before generating any population.
    if not 0.0 <= args.crossover_rate <= 1.0:
        parser.error("--crossover-rate must be between 0 and 1")

    # A seed is optional; the usual run remains non-deterministic.
    if args.seed is not None:
        random.seed(args.seed)

    if args.crossover:
        print(f"Experimental crossover enabled (rate: {args.crossover_rate:.2f})")

    # Store statistics from each evaluated generation.
    # These records will be exported to JSON after the simulation.
    generation_history = []

    # Initial population (G0)
    population = batch_generator(POPULATION_SIZE)

    # Evolution: G0 to G50
    for generation in range(GENERATIONS + 1):
        # Evaluate current generation
        results = evaluate_population(population)

        # Find best individual
        best = max(results, key=lambda result: result[2])

        # Calculate genetic diversity
        unique_genotypes = len(set(tuple(genes) for genes in population))

        # Calculate average fitness
        average_fitness = sum(result[2] for result in results) / len(results)

        # Observe score diversity without changing fitness or selection.
        fitness_diagnostics = analyze_fitness_distribution(results)

        print(
            f"G{generation:02d} | "
            f"Best: {best[0]} | "
            f"Genes: {best[1]} | "
            f"Fitness: {best[2]:.4f} | "
            f"Average: {average_fitness:.4f} | "
            f"Unique: {unique_genotypes}/{POPULATION_SIZE} | "
            f"Fitness values: {fitness_diagnostics['unique_fitness_4dp']}/{POPULATION_SIZE} | "
            f"Fitness SD: {fitness_diagnostics['fitness_std_dev']:.4f} | "
            f"Fitness mode count: {fitness_diagnostics['most_common_fitness_count']}"
        )

        # Save the statistics of the current generation.
        # A copy of the best genotype prevents accidental modifications.
        generation_history.append({
            "generation": generation,
            "best_hero": best[0],
            "best_genotype": best[1].copy(),
            "best_fitness": best[2],
            "average_fitness": average_fitness,
            "unique_genotypes": unique_genotypes,
            "population_size": len(population),
            # Additional diagnostic data; existing result fields are unchanged.
            "fitness_diagnostics": fitness_diagnostics
        })

        # Create next generation (except after G50)
        if generation < GENERATIONS:
            population = next_generation(
                results,
                use_crossover=args.crossover,
                crossover_rate=args.crossover_rate,
            )

    # Export all evaluated generations after the evolution is complete.
    output_path = export_results(
        generations=generation_history,
        parameters={
            "population_size": POPULATION_SIZE,
            "generations": GENERATIONS + 1,
            "elite_size": ELITE_SIZE,
            "max_mutation": MAX_MUTATION,
            "opponent": {
                "name": "Gojira",
                "genotype": [75, 60, 40, 25]
            },
            "random_seed": args.seed,
            # Record the genetic strategy without changing previous metrics.
            "crossover_enabled": args.crossover,
            "crossover_rate": args.crossover_rate if args.crossover else 0.0,
        },
    )

    # Display the location of the exported JSON file.
    print(f"Results exported to: {output_path}")


if __name__ == "__main__":
    main()
