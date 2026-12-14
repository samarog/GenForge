# Abstract Class: Character

import math
from abc import ABC, abstractmethod
class Character(ABC):

# constructor
    def __init__(self, name: str, hp: int, attack: int, defense: int, speed: int):
        self.name = name

        self.hp = hp
        self.attack = attack
        self.defense = defense
        self.speed = speed

        self.validate_attributes()
# end constructor

# constructor helpers
    def validate_attributes(self):
        attributes = [self.hp, self.attack, self.defense, self.speed]

        # Validate attribute types
        if not all(type(attribute) is int for attribute in attributes):
            raise TypeError("Invalid character attributes. All attributes must be integers.")

        # Validate attribute values
        validations = [
            lambda: attributes[0] > 0,
            lambda: self.speed > 0,
            lambda: self.attack > 0,
            lambda: self.defense > 0,
            lambda: self.hp + self.attack + self.defense + self.speed == 200
        ]

        if not all(validation() for validation in validations):
            raise ValueError("Invalid character attributes. Please review your character attributes.")

# end constructor helpers

# behaviors
    def take_damage(self, damage: int) -> None:
        if damage < 0:
            raise ValueError("Damage cannot be negative.") # stop negative values from raising hp
        self.hp -= damage
        if self.hp <= 0:
            self.hp = 0

    # Utiliza uma forward reference para permitir a anotação
    # da própria classe Character em versões anteriores ao Python 3.14.
    def attack_target(self, target: "Character", multiplier: float = 1) -> None:
        if not self.is_alive or not target.is_alive:
            return

        maximum_block: float = self.attack * 0.8
        effective_defense: float = min(target.defense, maximum_block)
        damage: int = max(1, math.ceil((self.attack - effective_defense) * multiplier))
        target.take_damage(damage)

    @property
    def is_alive(self) -> bool:
        return self.hp > 0
# end behaviors

# interfaces
    @abstractmethod
    def get_role(self) -> str:
        pass
# end interfaces
