import random

def gene_generator() -> list[int]:
    hp = random.randint(50, 197)
    attack = random.randint(1, 198 - hp)
    defense = random.randint(1, 199 - hp - attack)
    speed = 200 - hp - attack - defense

    return [hp, attack, defense, speed]