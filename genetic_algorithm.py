# Genotype Generator
import random
from FantasyNameGenerator.DnD import Halfling

from hero import Hero
from monster import Monster
from battle import Battle

# Rules
MIN_HP: int = 50
MIN_ATTACK: int = 1
MIN_DEFENSE: int = 1
MIN_SPEED: int = 1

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

# populator

def batch_generator(size: int) -> list[list[int]]:
    batch = []

    for _ in range(size):
        batch.append(gene_generator())

    return batch

population = batch_generator(30)

heroes = []

for p in population:
    name = Halfling.generate(Halfling.HalflingType.Male)
    hero = Hero(name, *p)
    heroes.append(hero)

for h in heroes:
    print(h)

for hero in heroes:
    gojira = Monster("Gojira", 100, 50, 30, 20)

    battle = Battle(hero, gojira)
    battle.simulate_battle(verbose=True)