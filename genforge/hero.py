# Class: Hero

from .character import Character

class Hero(Character):

    def get_role(self) -> str:
        return "Hero"

    def __str__(self):
        return f"> {self.name} | HP: {self.hp}, Attack: {self.attack}, Defense: {self.defense}, Speed: {self.speed}"

# run
if __name__ == "__main__":
    hero = Hero("Odin", 100, 25, 50, 25)
    print(hero.get_role())
    print(hero.name)
    print(hero.hp)
# end run