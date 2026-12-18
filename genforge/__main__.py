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
from .adaptive_mutation import AdaptiveMutationController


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
        "--adaptive-mutation", action="store_true",
        help="Increase mutation intensity after fitness stagnation.",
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
    if args.adaptive_mutation:
        print("Experimental adaptive mutation enabled (15 / 25 / 45 points)")

    # Each execution owns its own controller, so runs cannot share stagnation.
    adaptive_controller = (
        AdaptiveMutationController() if args.adaptive_mutation else None
    )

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

        # Determine next mutation intensity without changing the fitness score.
        mutation_limit = (
            adaptive_controller.observe(best[2])
            if adaptive_controller is not None else MAX_MUTATION
        )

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
            + (
                f" | Mutation max: {mutation_limit}"
                f" | Stagnation: {adaptive_controller.stagnant_generations}"
                if adaptive_controller is not None else ""
            )
        )

        # Save the statistics of the current generation.
        # A copy of the best genotype prevents accidental modifications.
        record = {
            "generation": generation,
            "best_hero": best[0],
            "best_genotype": best[1].copy(),
            "best_fitness": best[2],
            "average_fitness": average_fitness,
            "unique_genotypes": unique_genotypes,
            "population_size": len(population),
            # Additional diagnostic data; existing result fields are unchanged.
            "fitness_diagnostics": fitness_diagnostics
        }
        if adaptive_controller is not None:
            record["adaptive_mutation"] = {
                "mutation_limit": mutation_limit,
                "stagnant_generations": adaptive_controller.stagnant_generations,
            }
        generation_history.append(record)

        # Create next generation (except after G50)
        if generation < GENERATIONS:
            # Keep all arguments exactly as before when the option is disabled.
            evolution_options = {
                "use_crossover": args.crossover,
                "crossover_rate": args.crossover_rate,
            }
            if adaptive_controller is not None:
                evolution_options["mutation_limit"] = mutation_limit
            population = next_generation(results, **evolution_options)

    # Export all evaluated generations after the evolution is complete.
    parameters = {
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
    }
    if adaptive_controller is not None:
        parameters["adaptive_mutation"] = {
            "enabled": True,
            "base_limit": adaptive_controller.base_limit,
            "first_threshold": adaptive_controller.first_threshold,
            "first_limit": adaptive_controller.first_limit,
            "second_threshold": adaptive_controller.second_threshold,
            "second_limit": adaptive_controller.second_limit,
        }
    output_path = export_results(
        generations=generation_history,
        parameters=parameters,
    )

    # Display the location of the exported JSON file.
    print(f"Results exported to: {output_path}")


if __name__ == "__main__":
    main()
