# Genotype Generator
import random
from FantasyNameGenerator.DnD import Halfling
from hero import Hero
from monster import Monster
from battle import Battle
from fitness import Fitness

# Constants
MIN_HP: int = 50
MIN_ATTACK: int = 1
MIN_DEFENSE: int = 1
MIN_SPEED: int = 1

# Gene Engine
def gene_generator() -> list[int]:
    """
    Generate a random genotype with exactly 200 attribute points.
    Is uses sampling to produce cuts in order to make intervals.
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
    batch = []

    for _ in range(size):
        batch.append(gene_generator())

    return batch

population = batch_generator(30)

# Create heroes
heroes = []
results = []

for p in population:
    name = Halfling.generate(Halfling.HalflingType.Male)
    hero = Hero(name, *p)
    heroes.append(hero)

# for h in heroes:
#    print(h)

# Eval fitness
evaluator = Fitness()

for genes, hero in zip(population, heroes):
    gojira = Monster("Gojira", 100, 50, 30, 20)

    battle = Battle(hero, gojira)
    winner = battle.simulate_battle(verbose=False)

    if winner is hero:
        print(f"{hero.name} wins after {battle.turn} turns!")
    else:
        print(f"{gojira.name} wins after {battle.turn} turns!")

    fitness = evaluator.calculate_fitness(
        hero_won=winner is hero,
        turns=battle.turn,
        hero_initial_hp=battle.hero_initial_hp,
        hero_remaining_hp=battle.hero.hp,
        monster_initial_hp=battle.monster_initial_hp,
        monster_remaining_hp=battle.monster.hp
    )

    results.append((hero.name, genes, fitness))

# ranked = sorted(results, key = lambda result: result[2], reverse = True)

# for name, genes, fitness in ranked[:5]:
#    print(f"{name} | Genes: {genes} | Fitness: {fitness:.4f}")

def tournament_selection(results, verbose: bool = False):
    tournament = random.sample(results, 3)

    if verbose:
        for selected in tournament:
            print(f"Sample - Name: {selected[0]}, Genes: {selected[1]}, Fitness: {selected[2]:.4f}"
            )
    winner = max(tournament, key = lambda candidate: candidate[2])
    return winner # returns the tuple we need for the selection + mutation

selected = tournament_selection(results)

print(f"Selected: {selected[0]}")
print(f"Genes: {selected[1]}")
print(f"Fitness: {selected[2]:.4f}")

# mutation phase
parent_genotype = selected[1]

def mutate(parent_genotype: list[int]) -> list[int]:
    child_genotype = parent_genotype.copy()

    # Minimum values for each attribute
    minimums = [MIN_HP, MIN_ATTACK, MIN_DEFENSE, MIN_SPEED]

    # Choose two different attributes
    source, target = random.sample(range(4), 2)

    # Calculate how many points can be transferred
    available_points = child_genotype[source] - minimums[source]

    if available_points > 0:
        max_mutation = min(5, available_points)

        mutation_points = random.randint(1, max_mutation)

        child_genotype[source] -= mutation_points
        child_genotype[target] += mutation_points

    print(f"Parent: {parent_genotype}")
    print(f"Child:  {child_genotype}")

    # test radioactivity

    assert sum(child_genotype) == 200
    assert all(gene >= minimum for gene, minimum in zip(child_genotype, minimums))

    # return mutation
    return child_genotype

child_genotype = mutate(parent_genotype)

# Elitism
ranked = sorted(results, key=lambda result: result[2], reverse=True)

elite = ranked[:2]

# Next generation
next_population = []

for hero in elite:
    genes = hero[1].copy()
    next_population.append(genes)

print(f"Next population: {len(next_population)} heroes")

# Fill the next generation
while len(next_population) < 30:
    parent = tournament_selection(results)
    child_genotype = mutate(parent[1])
    next_population.append(child_genotype)

print(f"Next generation: {len(next_population)} heroes")


# test mutation
assert len(next_population) == 30

print(f"Generation 1: {len(population)} heroes")
print(f"Generation 2: {len(next_population)} heroes")

# Create heroes
heroes = []
results = []

for p in population:
    name = Halfling.generate(Halfling.HalflingType.Male)
    hero = Hero(name, *p)
    heroes.append(hero)

def evaluate_population(population: list[list[int]]) -> list[tuple]:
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
        gojira = Monster("Gojira", 100, 50, 30, 20)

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
