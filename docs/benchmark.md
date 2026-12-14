# GenForge benchmarks

**Changing Gojira changed which search method won.** The genetic algorithm (GA) found stronger heroes on average against Tank. Random search led against Classic and Assassin. In all three matchups, over 92% of the final GA population could beat Gojira.

## Results at G50

Each method had 1,530 battles per run. **Mean best** averages the highest fitness found in each of 100 runs. **Perfect** counts runs that found a full-health, one-turn win (fitness 1.0). **Win rate** counts all victorious heroes in the GA population, including imperfect wins.

| Gojira | GA mean best | Random mean best | GA perfect | Random perfect | GA win rate G00 → G50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Classic | 0.8180 | **0.9292** | 33/100 | 68/100 | 9.97% → 92.63% |
| Tank | **0.7699** | 0.7392 | 11/100 | 0/100 | 38.23% → 99.93% |
| Assassin | 0.9373 | **0.9982** | 15/100 | 98/100 | 23.23% → 96.60% |

### Runs that found a perfect hero

Each block represents approximately four runs. Numbers give exact counts out of 100.

```text
Classic   GA      ████████················· 33
          Random  █████████████████········ 68

Tank      GA      ███······················ 11
          Random  ·························  0

Assassin  GA      ████····················· 15
          Random  █████████████████████████ 98
```

## Experiment design

- Each matchup uses a separate population. Genes follow `[HP, attack, defense, speed]` and total 200 points. Classic is the project default. Tank and Assassin are benchmark variants.
- Seeds 0–99 give both methods and all three matchups identical starting heroes for each seed. Hero names were held constant. Combat itself is deterministic.
- The GA uses 30 heroes, two elites, tournaments of three and mutations of up to 15 points. Random search draws 30 fresh builds per batch from the project's initializer and tracks its best discovery.
- G00 through G50 give 51 batches per run, for **918,000 battles** across both methods and all matchups. The tables compare equal evaluation budgets at each checkpoint. The last two columns describe the current GA population.
- The charts show GA win rates on the same 0–100% scale. Each block represents approximately five percentage points.

## 1. Classic Gojira · `[75, 60, 40, 25]`

**The GA improved quickly, then stalled.** It led on mean best fitness at G10. By G15 random search had overtaken it. Only two more GA runs found a perfect hero after G10.

In 67 runs the best build was `[50, 78, 47, 25]`. Matching Gojira's speed wins initiative. Two hits of 38 damage defeat Gojira, and the hero survives the single counterattack with 37 HP. That reliable two-turn win scores 0.7283. A perfect alternative, `[55, 115, 5, 25]`, deals 75 damage immediately.

**GA population win rate**

```text
G00  ██··················   9.97%
G05  █████████████████···  82.67%
G10  ██████████████████··  91.47%
G25  ███████████████████·  93.27%
G50  ███████████████████·  92.63%
```

| Generation | GA mean best | Random mean best | GA mean fitness | GA win rate |
| --- | ---: | ---: | ---: | ---: |
| G00 | 0.6792 | 0.6792 | 0.2287 | 9.97% |
| G05 | 0.7914 | 0.7485 | 0.6494 | 82.67% |
| G10 | 0.8093 | 0.7938 | 0.7155 | 91.47% |
| G15 | 0.8112 | 0.8256 | 0.7229 | 92.57% |
| G20 | 0.8119 | 0.8447 | 0.7299 | 93.63% |
| G25 | 0.8150 | 0.8553 | 0.7288 | 93.27% |
| G30 | 0.8152 | 0.8738 | 0.7298 | 93.47% |
| G35 | 0.8152 | 0.8909 | 0.7295 | 92.40% |
| G40 | 0.8180 | 0.9044 | 0.7319 | 93.47% |
| G45 | 0.8180 | 0.9244 | 0.7336 | 93.37% |
| G50 | 0.8180 | 0.9292 | 0.7323 | 92.63% |

## 2. Tank Gojira · `[100, 30, 55, 15]`

**Almost every evolved hero won, yet perfect wins were rare.** The most frequent best build, `[60, 86, 24, 30]` (42 runs), hits twice per turn for 31 and 19 damage. Two turns deal exactly 100 damage. Defense blocks the maximum 24 points, leaving the hero with 54 HP.

A perfect double strike requires at least 117 attack and 30 speed. Those two attributes consume 147 points, leaving only 53 for HP and defense. A single lethal strike would require 155 attack, beyond the hero budget.

The initializer gives heroes at least 51 HP and 2 defense, leaving exactly one perfect starting build, `[51, 117, 2, 30]`. Mutation can reach 50 HP and 1 defense, opening more perfect combinations. This difference in reachable builds helps explain the GA's advantage. The comparison measures both search strategy and attribute bounds.

**GA population win rate**

```text
G00  ████████············  38.23%
G05  ████████████████████  99.40%
G10  ████████████████████  99.87%
G25  ████████████████████  99.97%
G50  ████████████████████  99.93%
```

| Generation | GA mean best | Random mean best | GA mean fitness | GA win rate |
| --- | ---: | ---: | ---: | ---: |
| G00 | 0.6917 | 0.6917 | 0.3826 | 38.23% |
| G05 | 0.7378 | 0.7279 | 0.6986 | 99.40% |
| G10 | 0.7461 | 0.7333 | 0.7076 | 99.87% |
| G15 | 0.7464 | 0.7349 | 0.7072 | 99.93% |
| G20 | 0.7465 | 0.7358 | 0.7072 | 99.97% |
| G25 | 0.7465 | 0.7367 | 0.7063 | 99.97% |
| G30 | 0.7492 | 0.7372 | 0.7055 | 99.97% |
| G35 | 0.7518 | 0.7379 | 0.7052 | 99.97% |
| G40 | 0.7596 | 0.7387 | 0.7061 | 100.00% |
| G45 | 0.7596 | 0.7390 | 0.7109 | 99.90% |
| G50 | 0.7699 | 0.7392 | 0.7109 | 99.93% |

## 3. Assassin Gojira · `[50, 70, 15, 65]`

**The GA usually learned to survive the opening attacks.** In 82 runs its best build was `[78, 65, 56, 1]`. Gojira strikes twice for 14 and 9 damage. The hero survives with 55 HP and deals exactly 50 damage in reply. This one-turn victory scores about 0.9263.

For a perfect win, the hero can instead match 65 speed and spend 65 points on attack. For example, `[60, 65, 10, 65]` wins before Gojira acts. The GA found no additional perfect heroes after G05, while random search rose from 40 perfect runs at G05 to 98 at G50.

**GA population win rate**

```text
G00  █████···············  23.23%
G05  ███████████████████·  93.30%
G10  ███████████████████·  96.17%
G25  ███████████████████·  96.57%
G50  ███████████████████·  96.60%
```

| Generation | GA mean best | Random mean best | GA mean fitness | GA win rate |
| --- | ---: | ---: | ---: | ---: |
| G00 | 0.8556 | 0.8556 | 0.2977 | 23.23% |
| G05 | 0.9236 | 0.9394 | 0.8192 | 93.30% |
| G10 | 0.9329 | 0.9592 | 0.8505 | 96.17% |
| G15 | 0.9355 | 0.9728 | 0.8509 | 96.50% |
| G20 | 0.9364 | 0.9777 | 0.8513 | 96.17% |
| G25 | 0.9368 | 0.9823 | 0.8510 | 96.57% |
| G30 | 0.9371 | 0.9873 | 0.8554 | 96.43% |
| G35 | 0.9372 | 0.9910 | 0.8577 | 96.93% |
| G40 | 0.9372 | 0.9947 | 0.8518 | 96.47% |
| G45 | 0.9373 | 0.9965 | 0.8495 | 96.30% |
| G50 | 0.9373 | 0.9982 | 0.8543 | 96.60% |

## Takeaways

1. **Track both wins and perfect scores.** Tank had the highest final GA win rate and the lowest mean best score. Winning consistently and winning without taking damage are different goals.
2. **Extra generations helped most against Tank.** From G25 to G50, the GA gained nine perfect runs against Tank, one against Classic and zero against Assassin.
3. **Changing opponents did not eliminate stagnation.** The same tournament and mutation rules repeatedly favored a small set of successful builds. These experiments measure specialization against one opponent at a time. They do not establish how well a single hero performs across all three.

## Reproduce the results

Follow the [README setup](../README.md#run-the-project), then run the Python below from the repository root in a fresh process. The overrides apply only during the benchmark. The script prints the three most frequent best builds (first discovered in a tie), then generation, mean best fitness, population mean fitness, population win percentage and perfect run count.

```python
import random
from statistics import mean
from collections import Counter
from genforge import genetic_algorithm as ga
from genforge.monster import Monster

ga.Halfling.generate = lambda *_: "Hero"
for stats in [(75,60,40,25), (100,30,55,15), (50,70,15,65)]:
    ga.Monster = lambda name, *_: Monster(name, *stats)
    print(stats)
    for mode in ("GA", "Random"):
        rows = {g: [] for g in range(0,51,5)}
        builds = Counter()
        for seed in range(100):
            random.seed(seed)
            pop = ga.batch_generator(30)
            best = -1
            for g in range(51):
                results = ga.evaluate_population(pop)
                _, genes, score = max(results, key=lambda x: x[2])
                if score > best:
                    best, leader = score, tuple(genes)
                if g in rows:
                    scores = [r[2] for r in results]
                    rows[g].append((best, mean(scores), 100*sum(s>.49 for s in scores)/30, best==1))
                if g < 50:
                    pop = ga.next_generation(results) if mode=="GA" else ga.batch_generator(30)
            builds[leader] += 1
        print(mode, builds.most_common(3))
        for g, data in rows.items():
            a,b,c,d = zip(*data)
            print(g, round(mean(a),4), round(mean(b),4), round(mean(c),2), sum(d))
```
