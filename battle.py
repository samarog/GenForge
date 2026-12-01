# Simulator Class: Battle

from hero import Hero
from monster import Monster

class Battle:
    def __init__(self, hero: Hero, monster: Monster):
        self.hero = hero
        self.monster = monster
        self.turn = 1

    def simulate_battle(self):
        if not self.hero.is_alive or not self.monster.is_alive:
            return
        while self.hero.is_alive and self.monster.is_alive:
            if (self.hero.speed >= self.monster.speed):
                self.hero.attack_target(self.monster)
                if (self.hero.speed / self.monster.speed >= 2):
                    self.hero.attack_target(self.monster)
                self.monster.attack_target(self.hero)
            elif (self.monster.speed >= self.hero.speed):
                self.monster.attack_target(self.hero)
                if (self.monster.speed / self.hero.speed >= 2):
                    self.monster.attack_target(self.hero)
                self.hero.attack_target(self.monster)
            print(f"####### Turn: {self.turn}. ")
            print(f"{self.hero.name} has currently {self.hero.hp} HP.")
            print(f"{self.monster.name} has currently {self.monster.hp} HP.")
            print(f" ")
            self.turn += 1
# run

odin = Hero("Odin", 100, 40, 30, 30)
thor = Hero("Thor", 100, 40, 30, 30)
gojira = Monster("Gojira", 100, 50, 30, 20)
shaoKhan = Monster("Shao Khan", 110, 60, 15, 15)

battle = Battle(odin, gojira)
battle2 = Battle(thor, shaoKhan)

battle.simulate_battle()
battle2.simulate_battle()

# end run