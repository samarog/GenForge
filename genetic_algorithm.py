# Genotype Generator
import random

# Rules
MIN_HP: int = 50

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
    attack = second_strip + 1
    defense = third_strip + 1
    speed = fourth_strip + 1

    return [hp, attack, defense, speed]

# populator

def population_generator(size: int) -> list[list[int]] | None:
    population = []

    for i in range(size):
        population.append(gene_generator())

    return population
