# Genotype Generator
import random
from FantasyNameGenerator.DnD import Halfling
from hero import Hero
from monster import Monster
from battle import Battle
from fitness import Fitness
# Import the JSON exporter to save genetic algorithm results.
from results_exporter import export_results


# Constants
MIN_HP: int = 50
MIN_ATTACK: int = 1
MIN_DEFENSE: int = 1
MIN_SPEED: int = 1

POPULATION_SIZE: int = 30
ELITE_SIZE: int = 2
MAX_MUTATION: int = 15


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
def mutate(parent_genotype: list[int]) -> list[int]:
    """
    Create a descendant by applying a random genetic mutation.

    Copies the parent's genotype and attempts to transfer
    1 to MAX_MUTATION points from one attribute to another.

    Mutations preserve the total of 200 points and respect
    the minimum attribute values. If the selected source
    cannot donate points, the genotype remains unchanged.

    Args:
        parent_genotype (list[int]): The parent's original genes.

    Returns:
        list[int]: A new genotype, mutated or unchanged.
    """

    child_genotype = parent_genotype.copy()

    # Minimum values for each attribute
    minimums = [MIN_HP, MIN_ATTACK, MIN_DEFENSE, MIN_SPEED]

    # Choose two different attributes
    source, target = random.sample(range(4), 2)

    # Calculate how many points can be transferred
    available_points = child_genotype[source] - minimums[source]

    if available_points > 0:
        max_mutation = min(MAX_MUTATION, available_points)

        mutation_points = random.randint(1, max_mutation)

        child_genotype[source] -= mutation_points
        child_genotype[target] += mutation_points

    # Validate mutation
    assert sum(child_genotype) == 200
    assert all(
        gene >= minimum
        for gene, minimum in zip(child_genotype, minimums)
    )

    return child_genotype


def next_generation(results: list[tuple]) -> list[list[int]]:
    """
    Generate the next population using elitism and tournament selection.

    Preserves the two best genotypes and creates the remaining
    descendants through tournament selection and mutation.

    Args:
        results: Evaluated individuals containing
            (hero_name, genotype, fitness).

    Returns:
        A new population containing 30 genotypes.
    """

    # Elitism
    ranked = sorted(results, key=lambda result: result[2], reverse=True)
    elite = ranked[:ELITE_SIZE]

    next_population = []

    for hero in elite:
        next_population.append(hero[1].copy())

    # Generate descendants
    while len(next_population) < POPULATION_SIZE:
        parent = tournament_selection(results)
        child_genotype = mutate(parent[1])
        next_population.append(child_genotype)

    return next_population

# ##############################
# MAIN EXECUTION

GENERATIONS = 50

if __name__ == "__main__":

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

        print(
            f"G{generation:02d} | "
            f"Best: {best[0]} | "
            f"Genes: {best[1]} | "
            f"Fitness: {best[2]:.4f} | "
            f"Average: {average_fitness:.4f} | "
            f"Unique: {unique_genotypes}/{POPULATION_SIZE}"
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
            "population_size": len(population)
        })

        # Create next generation (except after G50)
        if generation < GENERATIONS:
            population = next_generation(results)

    # Export all evaluated generations after the evolution is complete.
    # The exporter creates the results directory when necessary.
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
            "random_seed": None
        },
        output_path="results/genforge_experiment.json"
    )

    # Display the location of the exported JSON file.
    print(f"Results exported to: {output_path}")
