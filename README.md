# GenForge — RPG Battle Simulator with Evolutionary Optimization

Academic project for **Advanced Programming in Python**.

> **Status:** turn-based combat prototype implemented. Evolutionary optimization and experiments are pending.

## Current implementation

- `character.py` defines the abstract `Character` class, with name, HP, attack, defense, and speed. It implements damage handling, the `is_alive` property, and a shared attack method. Damage is at least one point, HP stops at zero, and defeated characters cannot attack or be attacked.
- `hero.py` and `monster.py` define `Hero` and `Monster`, which inherit from `Character` and implement `get_role()` and `__str__()`.
- `battle.py` defines `Battle`. The faster character attacks first, with ties going to the hero. A character with at least twice its opponent's speed can attack twice per turn. The simulator prints the turn count and remaining HP and includes two example matches.
- The prototype uses predefined characters. The fixed point budget, population, fitness, genetic operators, automated experiments, and result tracking remain planned. The simulator currently prints its progress. It still needs to return an outcome that an experiment can use.

The initial proposal below describes the attribute-optimization direction. The final section presents three options for the group to discuss.

## 1. Overview

**GenForge** is a small, turn-based RPG battle simulator. The setting is intentionally simple: Warrior characters fight opponents with different characteristics.

The primary goal is **not to build a complete video game**, but to investigate whether a **simple evolutionary algorithm**, based on selection and mutation, can discover attribute distributions that improve a character's combat performance.

The project will be developed in Python, initially as a console application, without requiring a graphical interface, database, or external services.

## 2. Problem and Objective

Each Warrior has a limited pool of points to distribute among attributes such as **health, attack, and defense**. The distribution influences battle outcomes: investing more points in one attribute means investing fewer points in another.

**Main objective:** implement and analyze a character evolution process that seeks to improve combat performance **while keeping the total attribute-point budget constant**.

Evolution must be observable and measurable, rather than merely represented by visual improvements or arbitrary level increases.

## 3. Main Research Question

**Can an RPG character's combat performance be improved automatically through selection and mutation without increasing the total number of attribute points available?**

### Supporting Research Questions

1. Which distributions of health, attack, and defense perform best under the defined combat rules?
2. Does performance improve consistently across generations, or does it tend to plateau?
3. How do results change when the mutation probability is adjusted?
4. Does a character configuration that performs well against one opponent also perform well against other types of opponents?
5. Do different runs of the same algorithm produce similar solutions?
6. Does an evolved population outperform a simple baseline, such as randomly generated characters with the same point budget?

These are **questions to investigate**, not conclusions assumed in advance.

## 4. Initial Scope

### Included in the First Version

- **One evolvable character type:** Warrior.
- **Three main attributes:** health, attack, and defense.
- **A fixed attribute-point budget** for each Warrior.
- **Automatic turn-based battles** with simple, explicit rules.
- **Up to three opponent types**, each with a distinct profile.
- **A population of Warriors** with different attribute distributions.
- **Selection of stronger candidates and mutation** to produce new generations.
- **Result tracking** to compare generations and configurations.

### Outside the Initial Scope

- Maps, exploration, quests, levels, and inventory.
- Elaborate graphical interfaces or real-time gameplay.
- Multiple playable character classes (Mage, Archer, etc.).
- Databases or integration with online services.
- Genetic crossover between two parents: **a possible extension**, not a first-version requirement.
- Genetic programming based on evolving program trees: **not part of the initial proposal**.

## 5. Intended Workflow

1. Define the combat rules and create a character with specified attributes.
2. Simulate a complete battle and determine its winner.
3. Generate a group of Warriors with the same total attribute-point budget.
4. Have each Warrior face a comparable set of opponents.
5. Calculate a **fitness score** from the battle results.
6. Select better-performing candidates and create mutated variants.
7. Repeat across multiple generations and record the results.
8. Compare the initial population with later generations and a random baseline.

**Note:** character progression (gaining points after battle) is different from evolution through selection and mutation (searching for better distributions with constant resources). This project uses the latter approach.

## 6. Python Concepts to Explore

- Object-oriented programming: classes, objects, constructors, attributes, and methods.
- Composition and separation of responsibilities among characters, battles, and evolution.
- Data structures: lists and dictionaries.
- Loops, conditionals, functions, and parameter validation.
- Pseudorandom numbers and random **seeds** for reproducibility.
- Evaluation (**fitness**), selection, and mutation.
- Basic statistics for interpreting results (for example, win rates and averages).
- Reading and writing JSON, **if needed** to save experiments.

Inheritance and polymorphism may be introduced only when they serve a genuine need in the character design. They are not artificial requirements.

## 7. Planned Experiments and Metrics

To evaluate the algorithm, we may collect:

| Metric | What It Helps Us Understand |
| --- | --- |
| Win rate | Character effectiveness against the defined opponents |
| Best fitness per generation | Evolution of the strongest candidate |
| Average fitness per generation | Evolution of overall population performance |
| Attribute distribution | Which characteristics are favored |
| Generations without improvement | Possible stagnation of the process |
| Results across multiple random seeds | Sensitivity to randomness |

**Experimental control:** comparisons should use the same attribute budget and equivalent battle conditions. If battles include random events, simulations must be controlled or repeated to avoid misleading conclusions.

## 8. Decisions Still to Be Made

These choices will be made and justified during implementation rather than fixed prematurely:

- Total attribute-point budget and minimum/maximum values for each attribute.
- Damage formula, turn order, and victory conditions.
- Characteristics of the different opponents.
- Exact fitness formula and how defeats are penalized.
- Population size, number of generations, and mutation probability.
- Selection strategy and possible preservation of the best candidates (**elitism**).
- How results will be displayed and saved.

## 9. Development Plan — Micro-Steps

- [ ] **Step 1:** define the three attributes and the point budget.
- [x] **Step 2:** create the base `Character` class and concrete `Hero` class, with examples of object creation.
- [x] **Step 3:** define an opponent and implement damage calculation.
- [x] **Step 4:** implement an automatic battle prototype with example matches. Returning a structured result is part of the next phase.
- [ ] **Step 5:** generate several random Warriors, all with the same point budget.
- [ ] **Step 6:** define fitness and evaluate each Warrior.
- [ ] **Step 7:** implement candidate selection.
- [ ] **Step 8:** implement mutations that preserve the point budget.
- [ ] **Step 9:** run evolution across multiple generations.
- [ ] **Step 10:** record, compare, and interpret the results.
- [ ] **Step 11:** test edge cases, review the code, and prepare the presentation.

Each step should produce something small, executable, and understandable before moving to the next.

## 10. Success Criteria

The project will be considered complete when it is possible to:

1. Run automatic battles with clearly defined rules.
2. Create and evolve a population without violating attribute constraints.
3. Observe and save metrics that support comparisons across generations.
4. Reproduce an experiment using parameters and a random seed.
5. Explain **why** the algorithm selected certain characters and what limitations apply to the results.

**Important:** evolutionary improvement is not guaranteed in every run. If tests show stagnation or inconsistent results, those are also valid findings to analyze.


## 11. Genetic algorithm options for the group

### Shared work for all three options

1. Make `Battle` return the winner, remaining HP for both characters, and the number of completed turns. Allow batch evaluations to run without printing every turn.
2. Start every evaluation with fresh characters. Combat changes HP, so reusing a character would affect the next match.
3. Define a fitness function and an evolution loop that initializes a population, evaluates candidates, selects parents, creates offspring, and preserves a small number of elites. Use a seed so experiments can be repeated.
4. Record the best and average fitness per generation. Compare the genetic algorithm with random search using the same number of candidate evaluations. Repeat with several seeds and test the combat rules, fitness ordering, and candidate constraints.

### Option 1 — Evolve a hero for one opponent

**Question.** What distribution of points gives the best performance against a fixed opponent?

- Represent a hero as `[hp, attack, defense, speed]`. Define a common total budget and legal minimums and maximums, including positive HP and speed. Generate a population of valid builds and keep the opponent's stats fixed.
- Run one match per candidate. Rank wins ahead of losses. Among wins, prefer higher remaining HP as a fraction of starting HP. Among losses, prefer lower remaining opponent HP.
- Mutate by moving points from one attribute to another within the bounds. If the group includes crossover, combine attributes from both parents and repair the child to restore the budget and bounds.
- Compare the evolved build with random valid builds. Show the final stats, the outcome against the fixed opponent, and how the best fitness changes across generations.

**Scope.** This option uses the current combat rules and adds the evolutionary loop and a single-opponent experiment.

### Option 2 — Evolve a hero for several opponents

**Question.** Can one build perform well against opponents with different combat styles?

- Reuse the fixed-budget representation and operators from Option 1. Define several fixed opponents with distinct profiles, such as a fast attacker, a durable defender, and a high-damage monster.
- Fight every training opponent once per candidate under the same conditions. Use multidimensional fitness, ranking builds first by number of wins and then, for example, by average fraction of HP remaining in wins. Give candidates with zero wins a defined tie-break score, such as the average damage dealt.
- Reserve a separate opponent profile for final evaluation. Compare the versatile build with random builds and, if the group implements both experiments, with a build evolved against just one opponent.
- Report outcomes per opponent alongside the overall score. This shows where a build performs well and where it struggles.

**Scope.** This option also uses the current combat rules. It adds several opponent profiles, aggregation across battles, and an evaluation against a profile excluded from training.

### Option 3 — Evolve combat decisions

**Question.** Which decisions improve combat performance when the hero's attributes are fixed?

- Extend `Battle` so characters can choose an action. Define the effects and limits of actions such as attack, defend, and heal. Specify how extra actions from speed interact with those rules. Limit healing and cap the number of turns so every evaluation terminates. Define how a draw scores.
- Keep the hero's attributes and initial resources fixed. Encode a strategy as a small rule table whose genes specify actions for situations such as low HP with healing available, low HP without healing, and normal HP.
- Evaluate each strategy against the same fixed opponents and opponent policies. For example, rank by wins, then by remaining HP. Include fixed strategies such as always attacking and a hand-written healing rule as additional baselines.
- Mutate by changing an action in one rule. If using crossover, inherit rules from both parents and validate the resulting table. Define a legal fallback for actions that are unavailable during a fight.
- Show a battle trace for a successful evolved strategy, including which rules it used. Compare it with the fixed and random strategies across the same opponents.

**Scope.** This option adds a decision layer and new combat rules before the genetic algorithm can evaluate strategies.

### Connection to the coursework

All three options use object-oriented programming for characters and battles, functions passed as arguments for fitness and ranking, and genetic algorithms for evaluating, selecting, and mutating candidates. 
Option 2 applies the multidimensional fitness covered in class directly. 
The shared tests can use `unittest` to verify combat behavior and the validity of offspring.