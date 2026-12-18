# Genotype Generator
import random
from FantasyNameGenerator.DnD import Halfling
from .hero import Hero
from .monster import Monster
from .battle import Battle
from .fitness import Fitness


# Constants
MIN_HP: int = 50
MIN_ATTACK: int = 1
MIN_DEFENSE: int = 1
MIN_SPEED: int = 1

POPULATION_SIZE: int = 30
ELITE_SIZE: int = 2
MAX_MUTATION: int = 15
GENERATIONS = 50


# Gene Engine
def gene_generator() -> list[int]:
    """
    Generate a random genotype with exactly 200 attribute points.
    It uses sampling to produce cuts in order to make intervals.
    HP must be at least 50. Attack, defense, and speed must be positive integers.

    Returns:
        list[int]: [hp, attack, defense, speed].
    """

    # Cuts
    samples = random.sample(range(1, 147), 3)
    cuts = sorted(samples)

    # Strip calculation
    first_strip = cuts[0]
    second_strip = cuts[1] - cuts[0]
    third_strip = cuts[2] - cuts[1]
    fourth_strip = 147 - cuts[2]

    # Genes
    hp = first_strip + MIN_HP
    attack = second_strip + MIN_ATTACK
    defense = third_strip + MIN_DEFENSE
    speed = fourth_strip + MIN_SPEED

    return [hp, attack, defense, speed]


# Population Engine
def batch_generator(size: int) -> list[list[int]]:
    """
    Generate an initial population of random genotypes.
    Each genotype contains exactly 200 attribute points.

    Args:
        size (int): Number of genotypes to generate.

    Returns:
        list[list[int]]: A list of randomly generated genotypes.
    """

    batch = []

    for _ in range(size):
        batch.append(gene_generator())

    return batch


# Evaluation
def evaluate_population(population: list[list[int]]) -> list[tuple]:
    """
    Evaluate the fitness of every genotype in a population.
    Creates a new Hero for each genotype, simulates a battle
    against Gojira, and calculates the resulting fitness score.

    Args:
        population (list[list[int]]): Genotypes to evaluate.

    Returns:
        list[tuple]: Evaluation results containing
        (hero_name, genotype, fitness).
    """

    heroes = []
    results = []

    # Create heroes
    for genes in population:
        name = Halfling.generate(Halfling.HalflingType.Male)
        hero = Hero(name, *genes)
        heroes.append(hero)

    # Evaluate fitness
    evaluator = Fitness()

    for genes, hero in zip(population, heroes):
        gojira = Monster("Gojira", 75, 60, 40, 25)

        battle = Battle(hero, gojira)
        winner = battle.simulate_battle(verbose=False)

        fitness = evaluator.calculate_fitness(
            hero_won=winner is hero,
            turns=battle.turn,
            hero_initial_hp=battle.hero_initial_hp,
            hero_remaining_hp=battle.hero.hp,
            monster_initial_hp=battle.monster_initial_hp,
            monster_remaining_hp=battle.monster.hp
        )

        results.append((hero.name, genes, fitness))

    return results


# Tournament Selection
def tournament_selection(results, verbose: bool = False):
    """
    Select a parent using tournament selection.
    Randomly samples three individuals from the population
    and selects the candidate with the highest fitness.

    Args:
        results (list[tuple]): Evaluated individuals containing
            (hero_name, genotype, fitness).
        verbose (bool): Whether to print tournament participants.

    Returns:
        tuple: The selected parent's name, genotype, and fitness.
    """

    tournament = random.sample(results, 3)

    if verbose:
        for selected in tournament:
            print(
                f"Sample - Name: {selected[0]}, "
                f"Genes: {selected[1]}, "
                f"Fitness: {selected[2]:.4f}"
            )

    winner = max(tournament, key=lambda candidate: candidate[2])

    return winner


# Mutation
def mutate(parent_genotype: list[int], max_mutation: int = MAX_MUTATION) -> list[int]:
    """
    Create a descendant by applying a random genetic mutation.

    Copies the parent's genotype and attempts to transfer
    1 to max_mutation points from one attribute to another.

    Mutations preserve the total of 200 points and respect
    the minimum attribute values. If the selected source
    cannot donate points, the genotype remains unchanged.

    Args:
        parent_genotype (list[int]): The parent's original genes.
        max_mutation (int): Maximum transfer size; defaults to the original 15.

    Returns:
        list[int]: A new genotype, mutated or unchanged.
    """

    # Reject invalid adaptive settings before consuming any random numbers.
    if type(max_mutation) is not int or max_mutation < 1:
        raise ValueError("max_mutation must be a positive integer.")

    child_genotype = parent_genotype.copy()

    # Minimum values for each attribute
    minimums = [MIN_HP, MIN_ATTACK, MIN_DEFENSE, MIN_SPEED]

    # Choose two different attributes
    source, target = random.sample(range(4), 2)

    # Calculate how many points can be transferred
    available_points = child_genotype[source] - minimums[source]

    if available_points > 0:
        transfer_limit = min(max_mutation, available_points)

        mutation_points = random.randint(1, transfer_limit)

        child_genotype[source] -= mutation_points
        child_genotype[target] += mutation_points

    # Validate mutation
    assert sum(child_genotype) == 200
    assert all(
        gene >= minimum
        for gene, minimum in zip(child_genotype, minimums)
    )

    return child_genotype


def crossover(parent_a: list[int], parent_b: list[int]) -> list[int]:
    """Combine two valid parent genotypes using arithmetic crossover.

    A random mixing coefficient combines the parents' available points
    after reserving the minimum for each attribute. The largest-remainder
    method converts the weighted values into integers without creating
    or losing points.

    Args:
        parent_a: First parent genotype [HP, Attack, Defense, Speed].
        parent_b: Second parent genotype in the same attribute order.

    Returns:
        A new valid genotype totaling exactly 200 points.

    Raises:
        TypeError: If a parent contains non-integer attributes.
        ValueError: If a parent violates the genotype constraints.
    """
    minimums = [MIN_HP, MIN_ATTACK, MIN_DEFENSE, MIN_SPEED]

    # Validate both parents before performing any genetic operation.
    for parent in (parent_a, parent_b):
        if len(parent) != len(minimums):
            raise ValueError("Each parent must contain exactly four genes.")
        if any(type(gene) is not int for gene in parent):
            raise TypeError("Parent genes must be integers.")
        if sum(parent) != 200 or any(
            gene < minimum for gene, minimum in zip(parent, minimums)
        ):
            raise ValueError("Parent genes must respect the 200-point limits.")

    # Reserve the mandatory minimums, so both parents have 147 free points.
    free_points = 200 - sum(minimums)
    weight_a = random.random()
    weight_b = 1.0 - weight_a

    # Blend each parent's free points; all blended values are non-negative.
    blended = [
        weight_a * (gene_a - minimum) + weight_b * (gene_b - minimum)
        for gene_a, gene_b, minimum in zip(parent_a, parent_b, minimums)
    ]

    # Round down first, then distribute the missing points to the largest
    # fractional remainders. This preserves exactly 200 integer points.
    integer_parts = [int(value) for value in blended]
    missing_points = free_points - sum(integer_parts)
    indices_by_remainder = sorted(
        range(len(minimums)),
        key=lambda index: blended[index] - integer_parts[index],
        reverse=True,
    )
    for index in indices_by_remainder[:missing_points]:
        integer_parts[index] += 1

    child = [
        minimum + free_part
        for minimum, free_part in zip(minimums, integer_parts)
    ]

    # Confirm that crossover has preserved the game's attribute rules.
    assert sum(child) == 200
    assert all(
        gene >= minimum for gene, minimum in zip(child, minimums)
    )
    return child


def next_generation(
    results: list[tuple],
    use_crossover: bool = False,
    crossover_rate: float = 0.8,
    mutation_limit: int = MAX_MUTATION,
) -> list[list[int]]:
    """
    Generate a population using elitism, tournaments, and genetic operators.

    Without crossover, the original one-parent mutation path is preserved.
    When crossover is enabled, two parents may be blended before mutation.

    Args:
        results: Evaluated individuals as (name, genotype, fitness) tuples.
        use_crossover: Enable optional two-parent arithmetic crossover.
        crossover_rate: Probability of crossover per non-elite descendant.
        mutation_limit: Maximum transferable points; 15 by default.

    Returns:
        A new population containing 30 genotypes.

    Raises:
        ValueError: If the crossover probability is outside [0, 1].
    """
    if not 0.0 <= crossover_rate <= 1.0:
        raise ValueError("Crossover rate must be between 0 and 1.")
    if type(mutation_limit) is not int or mutation_limit < 1:
        raise ValueError("mutation_limit must be a positive integer.")

    # Elitism
    ranked = sorted(results, key=lambda result: result[2], reverse=True)
    elite = ranked[:ELITE_SIZE]

    next_population = []

    for hero in elite:
        next_population.append(hero[1].copy())

    # Generate descendants with the unchanged mutation operator.
    # The original one-parent path consumes no extra random numbers.
    while len(next_population) < POPULATION_SIZE:
        parent = tournament_selection(results)
        source_genes = parent[1]

        # Optionally combine two tournament winners before mutation.
        if use_crossover and random.random() < crossover_rate:
            second_parent = tournament_selection(results)
            source_genes = crossover(parent[1], second_parent[1])

        # Preserve the exact original path (including random draws) by default.
        # Only adaptive runs provide an explicit, possibly higher transfer limit.
        if mutation_limit == MAX_MUTATION:
            child_genotype = mutate(source_genes)
        else:
            child_genotype = mutate(source_genes, max_mutation=mutation_limit)
        next_population.append(child_genotype)

    return next_population
