import random

# rules
MIN_HP: int = 50

# cuts
for _ in range(10):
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
    pass
