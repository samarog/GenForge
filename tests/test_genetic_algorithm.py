# ============================================================
# GenForge - Genetic Algorithm Unit Tests
#
# Purpose:
# Verify that the genetic algorithm generates valid characters,
# preserves attribute constraints during mutation, selects
# suitable parents, keeps elite individuals, and evaluates
# populations correctly.
# ============================================================

"""Unit tests for the genetic operators"""

# Import random to control the pseudo-random operations used by
# the genetic algorithm and make test execution reproducible.
import random

# Import the standard Python framework for automated unit tests.
import unittest

# Import patch to temporarily replace random operations or
# external dependencies with predictable values during tests.
from unittest.mock import patch

# Import the project module under a short alias.
# The tests exercise its public functions and configuration values.
from genforge import genetic_algorithm as ga


# ============================================================
# GENETIC ALGORITHM TEST CLASS
# ============================================================

class TestGeneticAlgorithm(unittest.TestCase):
    """Check genotype constraints, selection, mutation, and elitism."""

    # --------------------------------------------------------
    # TEST SETUP AND CLEANUP
    # --------------------------------------------------------

    # Saves the random state and ensures reproducible tests.
    def setUp(self):
        """Save the global random state and make each test reproducible."""

        # Remember the state used before this test so the random
        # operations performed here will not affect other tests.
        self.previous_random_state = random.getstate()

        # Use a fixed seed to obtain the same pseudo-random sequence
        # whenever the test suite runs against the same implementation.
        random.seed(20261214)

    # Restores the original random state after each test.
    def tearDown(self):
        """Restore the random state to avoid affecting other tests."""

        # unittest calls tearDown() after each test method.
        # Restore the original random state to isolate the tests.
        random.setstate(self.previous_random_state)

    # --------------------------------------------------------
    # SHARED GENOTYPE VALIDATION
    # --------------------------------------------------------

    # Helper method that validates genotype constraints.
    @staticmethod
    def assert_valid_genotype(genes):
        """Check the attribute layout and the project's point limits."""

        # A genotype stores four attributes in this order:
        # [HP, Attack, Defense, Speed].
        if len(genes) != 4:
            raise AssertionError("A genotype must contain exactly four attributes.")

        # Every character has exactly 200 points to distribute.
        # Mutation and initial generation must preserve this total.
        if sum(genes) != 200:
            raise AssertionError("A genotype must contain exactly 200 points.")

        # Compare each gene with the minimum defined in the project.
        # zip() pairs each attribute with its corresponding minimum.
        for gene, minimum in zip(
            genes,
            [ga.MIN_HP, ga.MIN_ATTACK, ga.MIN_DEFENSE, ga.MIN_SPEED]
        ):
            # Attribute values must be integers and must not fall
            # below their respective minimum allowed values.
            if not isinstance(gene, int) or gene < minimum:
                raise AssertionError("Genotype contains an invalid attribute.")

    # --------------------------------------------------------
    # TESTS 1-3: RANDOM GENOTYPES AND INITIAL POPULATIONS
    # --------------------------------------------------------

    # Verifies that generated genotypes have valid attributes totaling 200 points.
    def test_gene_generator_respects_all_constraints(self):
        """Every generated genotype must be valid, even across many samples."""

        # Generate 1,000 candidate genotypes to check that the
        # generator consistently respects all attribute limits.
        for _ in range(1000):
            # subTest() identifies the current sample if a failure occurs,
            # without stopping the remaining samples immediately.
            with self.subTest(sample=_):
                self.assert_valid_genotype(ga.gene_generator())

    # Ensures that the generated population has the requested size.
    def test_batch_generator_has_requested_size(self):
        """An initial population must have the requested number of individuals."""

        # Request the population size configured by the algorithm.
        population = ga.batch_generator(ga.POPULATION_SIZE)

        # The current project configuration requires 30 individuals.
        self.assertEqual(len(population), 30)

        # Check that every member of the generated population is valid.
        for genes in population:
            self.assert_valid_genotype(genes)

    # Verifies that requesting zero individuals returns an empty population.
    def test_zero_sized_batch_is_empty(self):
        """Requesting zero individuals must produce an empty population."""

        # An empty population request must return an empty list,
        # rather than generating characters unexpectedly.
        self.assertEqual(ga.batch_generator(0), [])

    # --------------------------------------------------------
    # TESTS 4-7: MUTATION
    # --------------------------------------------------------

    # Ensures that mutations preserve attribute limits and the 200-point total.
    def test_mutation_preserves_constraints(self):
        """Repeated mutations must preserve the 200-point constraint."""

        # Start from a balanced and valid genotype.
        parent = [80, 40, 40, 40]

        # Apply successive mutations and validate every result.
        # This checks that mutation never creates or removes points
        # and never violates the minimum attribute values.
        for _ in range(1000):
            parent = ga.mutate(parent)
            self.assert_valid_genotype(parent)

    # Verifies that mutation does not change the original genotype.
    def test_mutation_does_not_modify_the_parent(self):
        """Mutation must return a new list without changing the original."""

        # Keep a copy to compare with the original after mutation.
        parent = [80, 40, 40, 40]
        original = parent.copy()

        # Produce a child genotype from the parent.
        child = ga.mutate(parent)

        # The parent's values must remain unchanged.
        self.assertEqual(parent, original)

        # The child must be a different list object, even if a
        # mutation attempt happens to leave the values unchanged.
        self.assertIsNot(child, parent)

    # Verifies that mutation transfers points correctly between two attributes.
    def test_mutation_transfers_points_between_two_genes(self):
        """A controlled mutation transfers points without creating new ones."""

        # Use a known genotype to check an exact transfer of points.
        parent = [80, 40, 40, 40]

        # Replace random.sample() with a fixed pair of gene indices:
        # index 0 = HP (donor), index 1 = Attack (receiver).
        with patch.object(ga.random, "sample", return_value=[0, 1]):
            # Force the transfer amount to be exactly five points.
            with patch.object(ga.random, "randint", return_value=5):
                child = ga.mutate(parent)

        # HP decreases by 5 and Attack increases by 5.
        # Defense, Speed, and the total of 200 remain unchanged.
        self.assertEqual(child, [75, 45, 40, 40])

        # Mutating a parent must not modify the source genotype.
        self.assertEqual(parent, [80, 40, 40, 40])

    # Prevents mutation when the source attribute cannot spare points.
    def test_mutation_keeps_genotype_when_donor_is_at_minimum(self):
        """A gene at its minimum cannot donate any attribute points."""

        # Attack, Defense, and Speed have their minimum values.
        parent = [197, 1, 1, 1]

        # Force Attack (index 1) to be the donor and
        # Defense (index 2) to be the receiver.
        with patch.object(ga.random, "sample", return_value=[1, 2]):
            child = ga.mutate(parent)

        # The transfer is not allowed because Attack cannot
        # fall below its minimum. The gene values stay the same.
        self.assertEqual(child, parent)

        # Even without a valid transfer, the function must return
        # a separate list and preserve the original object.
        self.assertIsNot(child, parent)

    # --------------------------------------------------------
    # TESTS 8-10: TOURNAMENT SELECTION AND ELITISM
    # --------------------------------------------------------

    # Ensures that tournament selection chooses the candidate with the highest fitness.
    def test_tournament_selects_best_sampled_individual(self):
        """Selection must choose the highest fitness in the sampled tournament."""

        # Every tuple contains (name, genotype, fitness).
        # The highest-fitness individual in the entire population
        # is deliberately excluded from the tournament sample.
        candidates = [
            ("Low", [80, 40, 40, 40], 0.1),
            ("Medium", [90, 30, 40, 40], 0.4),
            ("High", [100, 30, 30, 40], 0.7),
            ("Not sampled", [110, 30, 30, 30], 0.9),
        ]

        # Make the tournament use only the first three individuals,
        # simulating a predictable random sample of candidates.
        with patch.object(ga.random, "sample", return_value=candidates[:3]):
            chosen = ga.tournament_selection(candidates)

        # The selected parent must be the best IN THE TOURNAMENT,
        # not necessarily the best in the entire population.
        self.assertIs(chosen, candidates[2])

    # Verifies that the next generation contains 30 valid genotypes.
    def test_next_generation_preserves_size_and_validity(self):
        """A new generation must contain 30 valid genotypes."""

        # Build evaluated individuals with increasing fitness scores.
        # These tuples represent the results of a completed generation.
        results = [
            (f"Hero {i}", ga.gene_generator(), i / 100)
            for i in range(ga.POPULATION_SIZE)
        ]

        # Produce the next population through selection,
        # elitism, and mutation as implemented by the project.
        population = ga.next_generation(results)

        # The next generation must retain the configured size.
        self.assertEqual(len(population), ga.POPULATION_SIZE)

        # All new genotypes must still respect the 200-point rule.
        for genes in population:
            self.assert_valid_genotype(genes)

    # Ensures that elitism preserves independent copies of the two best genotypes.
    def test_next_generation_copies_the_two_best_elites(self):
        """Elitism must preserve the best two genotypes without shared lists."""

        # Construct a population in which the fitness increases
        # with the index, making the two best individuals known.
        results = [
            (f"Hero {i}", ga.gene_generator(), i / 100)
            for i in range(ga.POPULATION_SIZE)
        ]

        # Extract the best and second-best original genotypes.
        highest = results[-1][1]
        second_highest = results[-2][1]

        # The algorithm should copy the top two individuals directly
        # into the beginning of the next generation (elitism).
        population = ga.next_generation(results)

        # Check that the copied elite genotypes keep their values.
        self.assertEqual(population[:2], [highest, second_highest])

        # Check that elites are copied, not reused as mutable
        # references to the original genotype lists.
        self.assertIsNot(population[0], highest)
        self.assertIsNot(population[1], second_highest)

    # --------------------------------------------------------
    # TEST 11: POPULATION EVALUATION
    # --------------------------------------------------------

    # Verifies that every individual receives a fitness score.
    def test_evaluate_population_returns_fitness_for_each_individual(self):
        """Every candidate must be evaluated and receive a fitness score."""

        # Create a small, known population for a focused test.
        population = [
            [100, 30, 30, 40],
            [75, 60, 40, 25],
        ]

        # Preserve the input to confirm that fitness evaluation
        # does not modify the original genotypes.
        original = [genes.copy() for genes in population]

        # Replace the external name generator with a fixed name.
        # This isolates the behavior being tested from random names.
        with patch.object(ga.Halfling, "generate", return_value="Test Hero"):
            results = ga.evaluate_population(population)

        # Each input individual must produce one evaluation record.
        self.assertEqual(len(results), len(population))

        # Verify that evaluation returns the original genotype values.
        self.assertEqual([result[1] for result in results], population)

        # Verify that the input population was not modified.
        self.assertEqual(population, original)

        # Each evaluation record contains a name, genotype, and
        # fitness score within the expected interval [0, 1].
        for name, genes, fitness in results:
            self.assertEqual(name, "Test Hero")
            self.assert_valid_genotype(genes)
            self.assertGreaterEqual(fitness, 0.0)
            self.assertLessEqual(fitness, 1.0)


# ============================================================
# TEST EXECUTION
# ============================================================

# Start the unittest runner when the file is executed directly.
# When imported by unittest discovery, this block does not run.
if __name__ == "__main__":
    # Allow this module to be executed directly or discovered by unittest.
    unittest.main()
