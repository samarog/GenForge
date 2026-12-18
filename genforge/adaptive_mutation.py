"""Choose mutation intensity from the current evolutionary stagnation.

This component observes the existing fitness scores; it never calculates
combat damage, alters the fitness formula, or modifies a genotype directly.
"""

import math
from dataclasses import dataclass, field

from .genetic_algorithm import MAX_MUTATION


@dataclass
class AdaptiveMutationController:
    """Increase the mutation transfer limit after unsuccessful generations.

    Stagnation counts consecutive evaluated generations without an improvement
    in the *best* fitness. At each improvement the limit returns to its normal
    value. Once the global maximum of 1.0 is found, the normal limit is kept.

    The mutation remains a transfer between two attributes and must still
    respect the existing 200-point constraint and mandatory gene minimums.
    """

    base_limit: int = MAX_MUTATION
    first_threshold: int = 5
    first_limit: int = 25
    second_threshold: int = 10
    second_limit: int = 45
    best_fitness: float | None = field(default=None, init=False)
    stagnant_generations: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        """Validate settings before starting the adaptive experiment."""
        integer_values = (
            self.base_limit, self.first_threshold, self.first_limit,
            self.second_threshold, self.second_limit,
        )
        if any(type(value) is not int or value <= 0 for value in integer_values):
            raise ValueError("Mutation limits and thresholds must be positive integers.")
        if self.first_threshold >= self.second_threshold:
            raise ValueError("The second threshold must exceed the first.")
        if not self.base_limit <= self.first_limit <= self.second_limit:
            raise ValueError("Mutation limits must not decrease between levels.")

    # Keep the controller independent from the battle simulator and scoring.
    def observe(self, best_fitness: float) -> int:
        """Update stagnation and return the limit for the NEXT generation.

        Args:
            best_fitness: Highest score of the currently evaluated population.

        Returns:
            Maximum number of points transferable by each mutation.

        Raises:
            ValueError: If the reported score is not a finite value in [0, 1].
        """
        if (
            isinstance(best_fitness, bool)
            or not isinstance(best_fitness, (int, float))
            or not math.isfinite(best_fitness)
            or not 0.0 <= best_fitness <= 1.0
        ):
            raise ValueError("best_fitness must be a finite score between 0 and 1.")

        # A new record resets the counter; an unchanged score extends the plateau.
        if self.best_fitness is None or best_fitness > self.best_fitness + 1e-12:
            self.best_fitness = float(best_fitness)
            self.stagnant_generations = 0
        elif best_fitness < self.best_fitness - 1e-12:
            # With elitism the best score is non-decreasing; reject stale data.
            raise ValueError("The best fitness must not decrease across generations.")
        else:
            self.stagnant_generations += 1

        # A perfect score cannot be improved under the existing fitness formula.
        if self.best_fitness >= 1.0:
            self.stagnant_generations = 0
            return self.base_limit
        if self.stagnant_generations >= self.second_threshold:
            return self.second_limit
        if self.stagnant_generations >= self.first_threshold:
            return self.first_limit
        return self.base_limit
