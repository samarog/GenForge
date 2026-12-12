import random

# rules
MIN_HP: int = 50

# cuts
samples = random.sample(range(1, 150), 3)
cuts = sorted(samples)
print(cuts)

# genotype generator
def gene_generator() -> list[int]:
    """
    Generate a random genotype with exactly 200 attribute points.

    Distributes points across HP, attack, defense, and speed.
    HP must be at least 50, while all other attributes must be
    positive integers.

    Each attribute is generated within a range that reserves
    enough points for the remaining attributes. Speed is
    calculated last to guarantee a total of exactly 200 points.

    Returns:
        list[int]: [hp, attack, defense, speed] <--------- this is a genotype
    """

    hp = random.randint(50, 197)
    attack = random.randint(1, 198 - hp)
    defense = random.randint(1, 199 - hp - attack)
    speed = 200 - hp - attack - defense

    return [hp, attack, defense, speed]

# test
for _ in range(5):
    genes = gene_generator()
    print(genes, sum(genes))