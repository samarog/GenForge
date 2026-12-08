# GenForge — RPG Battle Simulator with Evolutionary Optimization

Academic project for **Advanced Programming in Python**.

> **Status (December 2026):** functional turn-based combat prototype with speed-based turn order, capped defense, reduced-damage second attacks, and hero-only fatigue. The 200-point character budget has been defined and constructor validation has been discussed/implemented during development, but the latest source files have not been independently reviewed. Structured results, fitness, genetic optimization, and experiments remain pending.

## Current implementation

- `character.py` defines abstract `Character` (`ABC`) with `name`, `hp`, `attack`, `defense`, and `speed`, plus `take_damage()`, `attack_target()`, `is_alive`, and abstract `get_role()`.
- `hero.py` and `monster.py` define `Hero` and `Monster`, inherit shared behavior, and implement `get_role()` and `__str__()`.
- `battle.py` defines `Battle` and its `simulate_battle()` loop. The faster character attacks first; equal speeds favor the hero. An attacker with at least twice the opponent's speed gets **one additional attack** at **60% of the normal damage** (never more than two attacks in a turn).
- Defense may cancel **at most 80% of the incoming attack**. Damage is rounded up to an integer, with at least 1 damage for a valid attack.
- **Hero-only fatigue** starts at the end of turn **10**: the hero loses 2 HP if **both characters are still alive** after attacks. Monsters do not suffer fatigue. Losing HP to fatigue can end the battle.
- The battle currently **prints** turn-by-turn HP and announces a winner. It does **not yet return a structured result** suitable for automatic fitness calculation. In the last shared version, the final winner message has an off-by-one turn count (`self.turn` is increased after each completed turn).
- The agreed character build uses **exactly 200 points** across HP + attack + defense + speed, with HP > 0, speed > 0, attack >= 0, and defense >= 0. Constructor validation was discussed in the implementation; confirm that these checks are present in the committed `character.py` and that all example characters comply.
- The prototype currently uses hand-written character builds. Random populations, fitness scoring, genetic operators, automated experiments, and result tracking remain planned.

### Combat rules (current design)

| Rule | Definition |
| --- | --- |
| Attribute budget | `hp + attack + defense + speed == 200` at character creation |
| Attribute bounds | `hp > 0`, `speed > 0`, `attack >= 0`, `defense >= 0` |
| Initiative | Higher `speed` attacks first; ties favor `Hero` |
| Extra attack | If `attacker.speed >= defender.speed * 2`, one extra attack (maximum two) |
| Extra-attack damage | 60% of the regular calculated damage, rounded up |
| Maximum defense block | `min(target.defense, attacker.attack * 0.8)` |
| Regular damage | `max(1, ceil(attacker.attack - effective_defense))` |
| Multiplied damage | `max(1, ceil((attacker.attack - effective_defense) * multiplier))` |
| Defeated characters | HP cannot drop below 0; a defeated character cannot attack |
| Fatigue | At the **end** of every turn from turn 10 onward, hero loses 2 HP **only if both are alive** |
| Critical hits | Not included (deliberate decision) |
| Winner | The surviving character when the loop ends; currently printed, not returned |

**Important distinction:** starting HP is part of the 200-point *build*, but HP also decreases during battle. For evolution, always score characters using their **initial build** and start each match with **fresh instances**. The combat HP remaining is a separate outcome measure.

**Scope note:** the rules above reflect the most recently shared code and decisions, not an automated verification of the full repository. The README retains three possible evolutionary directions in Section 11; the group has not yet selected one.

## 1. Overview

**GenForge** is a small, turn-based RPG battle simulator. The setting is intentionally simple: Warrior characters fight opponents with different characteristics.

The primary goal is **not to build a complete video game**, but to investigate whether a **simple evolutionary algorithm**, based on selection and mutation, can discover attribute distributions that improve a character's combat performance.

The project will be developed in Python, initially as a console application, without requiring a graphical interface, database, or external services.

## 2. Problem and Objective

Each Warrior has a limited pool of points to distribute among the four attributes **health (HP), attack, defense, and speed**. The distribution influences battle outcomes: investing more points in one attribute means investing fewer points in another.

**Main objective:** implement and analyze a character evolution process that seeks to improve combat performance **while keeping the total attribute-point budget constant**.

Evolution must be observable and measurable, rather than merely represented by visual improvements or arbitrary level increases.

## 3. Main Research Question

**Can an RPG character's combat performance be improved automatically through selection and mutation without increasing the total number of attribute points available?**

### Supporting Research Questions

1. Which distributions of health, attack, defense, and speed perform best under the defined combat rules?
2. Does performance improve consistently across generations, or does it tend to plateau?
3. How do results change when the mutation probability is adjusted?
4. Does a character configuration that performs well against one opponent also perform well against other types of opponents?
5. Do different runs of the same algorithm produce similar solutions?
6. Does an evolved population outperform a simple baseline, such as randomly generated characters with the same point budget?

These are **questions to investigate**, not conclusions assumed in advance.

## 4. Initial Scope

### Included in the First Version

- **One evolvable character type:** Warrior.
- **Four attributes:** HP, attack, defense, and speed.
- **Exactly 200 points** per character build, with positive initial HP and speed.
- **Automatic turn-based battles** with speed-based initiative, capped defense, one possible reduced-damage extra attack, and hero-only fatigue.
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

1. Define and validate a 200-point character build with four attributes.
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
- Abstract base classes (`ABC`), inheritance, overriding, and polymorphism with `Character`, `Hero`, and `Monster`.
- Composition and separation of responsibilities among characters, battles, and evolution.
- Data structures: lists and dictionaries.
- Loops, conditionals, functions, and parameter validation (including exceptions).
- Optional exploration of `lambda`, generator expressions, and `all()` for composing validations; readability takes priority over forcing functional patterns.
- Pseudorandom numbers and random **seeds** for reproducibility.
- Evaluation (**fitness**), selection, and mutation.
- Basic statistics for interpreting results (for example, win rates and averages).
- Reading and writing JSON, **if needed** to save experiments.

Inheritance and polymorphism are already present in the character hierarchy. Higher-order functions may be useful later for passing fitness or selection functions, but are not required for every validation.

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

### Already agreed

- Each initial character build allocates **exactly 200 points** across four attributes.
- Starting HP and speed must be positive; attack and defense cannot be negative.
- Initiative uses speed; hero wins speed ties.
- Maximum two attacks per turn; extra attack at 60% damage.
- Defense blocks no more than 80% of incoming attack.
- Fatigue affects only the hero after turn 10, and only while both combatants remain alive.
- Critical hits are excluded, to avoid luck factor to be factored in the genetic algorithm.

### Still open

- Confirm constructor validation against the actual committed files and ensure test builds total 200.
- Correct the off-by-one winner turn count; decide how to represent failed-to-start battles.
- Return a structured battle outcome and allow quiet simulations for bulk evaluation.
- Define opponent profiles and whether they must all follow the same 200-point budget.
- Decide exact fitness formula, tie-breaking, and treatment of losses.
- Set population size, number of generations, mutation probability, and selection method.
- Decide whether to use elitism and whether crossover is in scope.
- Determine how results will be saved and displayed.

Checked items reflect the shared implementation and design discussion. Completion of source-level validation and tests still requires verification.

## 9. Success Criteria

The project will be considered complete when it is possible to:

1. Run automatic battles with clearly defined rules.
2. Create and evolve a population without violating attribute constraints.
3. Observe and save metrics that support comparisons across generations.
4. Reproduce an experiment using parameters and a random seed.
5. Explain **why** the algorithm selected certain characters and what limitations apply to the results.

**Important:** evolutionary improvement is not guaranteed in every run. If tests show stagnation or inconsistent results, those are also valid findings to analyze.

## 10. Genetic algorithm options for the group

### Shared work for all three options

1. Make `Battle` return the winner, remaining HP for both characters, and the number of completed turns. Allow batch evaluations to run without printing every turn.
2. Start every evaluation with fresh characters. Combat changes HP, so reusing a character would affect the next match.
3. Define a fitness function and an evolution loop that initializes a population, evaluates candidates, selects parents, creates offspring, and preserves a small number of elites. Use a seed so experiments can be repeated.
4. Record the best and average fitness per generation. Compare the genetic algorithm with random search using the same number of candidate evaluations. Repeat with several seeds and test the combat rules, fitness ordering, and candidate constraints.

### Option 1 — Evolve a hero for one opponent

**Question.** What distribution of points gives the best performance against a fixed opponent?

- Represent a hero as `[hp, attack, defense, speed]`. Use the 200-point budget and agreed minimums, including positive HP and speed. Generate a population of valid builds and keep the opponent's stats fixed.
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

All three options use object-oriented programming for characters and battles, and genetic algorithms for evaluating, selecting, and mutating candidates. Passing fitness or ranking functions as arguments is an available higher-order-function technique, not yet implemented. 
Option 2 would apply multidimensional fitness across several opponent profiles. 
The shared tests can use `unittest` to verify initiative, damage rounding, the 80% defense cap, the two-attack limit, fatigue edge cases, 200-point validation, turn counting, and the validity of offspring.
