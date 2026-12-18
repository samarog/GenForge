"""Summarize fitness-score diversity without changing genetic operations."""

from collections import Counter
from statistics import pstdev


def analyze_fitness_distribution(results: list[tuple]) -> dict[str, int | float]:
    """Measure how many distinct fitness values a population receives.

    Args:
        results: Evaluated individuals as (name, genotype, fitness) tuples.

    Returns:
        Diagnostic metrics for the evaluated population. Fitness groups
        use four decimal places to match the normal console display.

    Raises:
        ValueError: If the population contains no evaluation results.
    """
    if not results:
        raise ValueError("Cannot analyze an empty evaluated population.")

    # Compare scores using the same four-decimal precision printed by main().
    # This reveals ties that are visible in the existing generation logs.
    scores = [result[2] for result in results]
    displayed_scores = [f"{score:.4f}" for score in scores]
    frequencies = Counter(displayed_scores)

    # A tie for the best *displayed* score is not necessarily a tie at
    # full floating-point precision; this metric is intentionally visual.
    best_displayed_score = f"{max(scores):.4f}"
    most_common_displayed_score, most_common_count = frequencies.most_common(1)[0]

    # With the current Fitness formula, losses score below 0.5 and wins
    # score above 0.5. This derives a win count without changing the
    # (name, genotype, fitness) tuples or the combat implementation.
    victory_count = sum(score > 0.5 for score in scores)

    return {
        "unique_fitness_4dp": len(frequencies),
        "most_common_fitness_4dp": float(most_common_displayed_score),
        "most_common_fitness_count": most_common_count,
        "best_fitness_4dp_count": frequencies[best_displayed_score],
        "fitness_std_dev": pstdev(scores),
        "victory_count": victory_count,
        "victory_percentage": 100 * victory_count / len(scores),
    }
