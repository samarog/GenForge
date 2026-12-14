# Simulator Class: Battle

from .hero import Hero
from .monster import Monster

class Battle:
    def __init__(self, hero: Hero, monster: Monster):
        self.hero = hero
        self.monster = monster
        self.hero_initial_hp = hero.hp
        self.monster_initial_hp = monster.hp
        self.turn = 0

    def simulate_battle(self, verbose=False):
        if not self.hero.is_alive or not self.monster.is_alive:
            return

        while self.hero.is_alive and self.monster.is_alive:
            self.turn += 1

            if self.hero.speed >= self.monster.speed:
                self.hero.attack_target(self.monster)

                if self.hero.speed >= self.monster.speed * 2:
                    self.hero.attack_target(self.monster, 0.6)

                if self.monster.is_alive:
                    self.monster.attack_target(self.hero)

            else:
                self.monster.attack_target(self.hero)

                if self.monster.speed >= self.hero.speed * 2:
                    self.monster.attack_target(self.hero, 0.6)

                if self.hero.is_alive:
                    self.hero.attack_target(self.monster)

            if self.turn >= 10 and self.hero.is_alive and self.monster.is_alive:
                self.hero.take_damage(2)

            if verbose:
                print(f"####### End of turn: {self.turn}")
                print(f"{self.hero.name} has currently {self.hero.hp} HP.")
                print(f"{self.monster.name} has currently {self.monster.hp} HP.")
                print()

        # ...... and the winner is:
        if self.hero.is_alive:
            return self.hero

        return self.monster
# run
if __name__ == "__main__":
    odin = Hero("Odin", 100, 30, 20, 50)
    gojira = Monster("Gojira", 100, 30, 30, 40)
    battle = Battle(odin, gojira)
    battle.simulate_battle()

# end run