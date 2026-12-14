# Class: Monster

from .character import Character

class Monster(Character):

    def get_role(self) -> str:
        return "Monster"

    def __str__(self):
        return f"the instance attributes of Monster are: {self.name} for name, {self.hp} for HP left, {self.attack} for attack and {self.defense} for defense."

# run
if __name__ == "__main__": # it only runs if directly called
    monster = Monster("Gojira", 100, 50, 50, 50)
    monster.take_damage(30)
    print(monster.get_role())
    print(monster.name)
    print(monster.hp)

    print(monster)
# end run