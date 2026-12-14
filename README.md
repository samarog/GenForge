# GenForge

**Advanced Programming in Python · Completed academic project**

GenForge uses a genetic algorithm to answer one question. **How should a hero spend 200 attribute points to defeat Gojira as quickly as possible?** Among heroes that win in the same number of turns, the algorithm favors the one that keeps the largest fraction of its starting HP.

Each run evaluates 30 heroes across 51 populations, from G00 to G50. That adds up to **1,530 simulated battles** against the same opponent.

## Run the project

From the repository root, install the package with Python 3.13 or newer.

```sh
python -m pip install -e .
python -m genforge
```

The program prints one line per generation and writes the generation history to
`runs/genforge_experiment.json`. Each run replaces this local JSON file. The
script sets no random seed, so results vary between runs.

## Generate charts and run tests

```sh
python -m pip install -e ".[charts]"
python -m genforge.results_visualizer
python -m unittest discover -s tests -v
```

The visualizer reads the latest local run and writes three PNGs to
`runs/charts/`. The [reference JSON](reference/genforge_experiment.json) and
[reference charts](reference/charts/) are included with the project.

## Read the output

Three lines from one run show how the population changed.

```text
G00 | Best: Pimster | Genes: [58, 87, 39, 16] | Fitness: 0.6897 | Average: 0.2198 | Unique: 30/30
G25 | Best: Gonan | Genes: [50, 78, 47, 25] | Fitness: 0.7283 | Average: 0.6906 | Unique: 25/30
G50 | Best: Pimner | Genes: [50, 78, 47, 25] | Fitness: 0.7283 | Average: 0.6923 | Unique: 25/30
```

- **Best** is the highest-scoring hero in that generation. Names are generated at each evaluation, so track a build by its **Genes**.
- **Genes** lists `[HP, attack, defense, speed]` in that order.
- **Fitness** is the best score. **Average** is the mean score across all 30 heroes.
- **Unique** counts distinct attribute combinations. Two builds that differ by a single point count as distinct.

In this run, G25 and G50 had the same best build while the population average rose slightly. Its speed of 25 tied Gojira's, giving the hero the first attack. The hero dealt 38 damage twice, took 13 damage once and won with 37 of 50 HP remaining.

## How evolution works

| Setting | Value |
| --- | --- |
| Opponent | Gojira `[75, 60, 40, 25]` |
| Population size | 30 |
| Generational transitions | 50 |
| Elites copied unchanged | 2 |
| Tournament size | 3 |
| Maximum points transferred per mutation | 15 |

1. **Initialize.** Each hero starts with minimum attributes `[50, 1, 1, 1]`. Three random cuts divide the remaining 147 points into four positive amounts. Consequently, initial builds have at least `[51, 2, 2, 2]`. Mutation can reach the lower minimums.
2. **Evaluate.** Each genotype gets a fresh hero and a fresh Gojira. Combat is deterministic, so one battle gives the score for that pairing.
3. **Preserve the elites.** Copy the two highest-scoring builds into the next generation. This keeps the best score from decreasing.
4. **Select and mutate.** For each of the other 28 places, sample three candidates and copy the highest-scoring one. Pick two different attributes and transfer a random 1–15 points, limited by what the source can spare. If the source is at its minimum, the copy stays unchanged.
5. **Repeat** until G50 has been evaluated. Each child inherits from one parent. The algorithm uses no crossover.

## Combat rules

All characters must have four positive attributes totaling exactly 200 points. The genetic algorithm applies the additional HP minimum described above.

- Higher speed acts first. The hero wins ties.
- A character with at least twice the opponent's speed gets a second strike at 60% damage before the opponent can respond.
- Defense blocks at most 80% of the attack value. Each strike rounds damage up after applying its multiplier and deals at least 1 HP.
- Defeated characters cannot act. HP stops at zero.
- At the end of turn 10 and every turn thereafter, the hero loses 2 HP if both combatants are still alive. Fatigue can end the battle.

```text
blocked = min(defender.defense, attacker.attack × 0.8)
damage  = max(1, ceil((attacker.attack − blocked) × multiplier))
```

The multiplier is 1 for the first strike and 0.6 for the second.

## Fitness

Let `T` be the number of turns played, `H` the fraction of starting hero HP remaining and `M` the fraction of starting monster HP remaining.

| Outcome | Score |
| --- | --- |
| Defeat | `0.49 × (1 − M)` |
| Victory | `0.5 + 0.5 / T − 0.5 × (1 − H) / (T × (T + 1))` |

Every victory outranks every defeat. A faster win always outranks a slower win. Among defeats, dealing more damage earns a higher score. A one-turn win at full HP scores **1.0**.

## Replay a battle

Run this example from the repository root to inspect the G50 build above. Pass `verbose=True` to print both characters' HP after each turn.

```python
from genforge.battle import Battle
from genforge.hero import Hero
from genforge.monster import Monster

hero = Hero("Pimner", 50, 78, 47, 25)
gojira = Monster("Gojira", 75, 60, 40, 25)
battle = Battle(hero, gojira)
winner = battle.simulate_battle(verbose=True)
print(winner.name, battle.turn, hero.hp, gojira.hp)
# Pimner 2 37 0
```

## Results and limitations

A separate comparison used seeds 0–99, 1,530 evaluations per run and a constant hero name to isolate the randomness of the search. Random search sampled fresh builds with the same generator and kept the best score seen. The table reports the mean of each run's best score and the number of runs that reached 1.0.

| Search method | Mean best fitness | Perfect runs |
| --- | ---: | ---: |
| Genetic algorithm, 5-point mutation limit | 0.7496 | 7/100 |
| Genetic algorithm, 15-point limit (default) | 0.8180 | 33/100 |
| Random search | 0.9292 | 68/100 |

With the default settings, the average share of heroes that defeated Gojira rose from **9.97% at G00 to 92.63% at G50**. Random search found a perfect build more often. The benchmark was run separately and is outside the standard program output.

The results apply to this opponent. Speed thresholds help explain why small changes can leave fitness unchanged. Against Gojira, every speed from 25 through 49 gives the hero the first strike, but only 50 or more unlocks a second strike. The search can settle on a successful build without finding a perfect one.

## Source files

| File | Responsibility |
| --- | --- |
| [genetic_algorithm.py](genforge/genetic_algorithm.py) | Population generation, evaluation, selection and mutation |
| [character.py](genforge/character.py) | Abstract character class, attribute validation, damage and survival |
| [hero.py](genforge/hero.py) and [monster.py](genforge/monster.py) | Concrete character roles and display methods |
| [battle.py](genforge/battle.py) | Turn order, attacks, fatigue and winner |
| [fitness.py](genforge/fitness.py) | Battle outcome validation and scoring |
| [__main__.py](genforge/__main__.py) | Experiment execution, progress reporting and export |
| [results_exporter.py](genforge/results_exporter.py) | JSON export |
| [results_visualizer.py](genforge/results_visualizer.py) | Chart generation |

See the [report](docs/report.md), [benchmark](docs/benchmark.md) and
[historical validation log](docs/20261214_AAL_changes.md) for the academic deliverables.
