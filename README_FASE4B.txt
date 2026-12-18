GenForge V2 — Fase 4B: benchmark da mutacao adaptativa
Branch: 20261218_AAL_GenForgeV2

Extrair este ZIP na raiz do repositorio GenForge.
Foram adicionados APENAS tres ficheiros novos:
  genforge/benchmark_adaptive_mutation.py
  tests/test_benchmark_adaptive_mutation.py
  docs/benchmark_adaptive_mutation.md

O jogo, os combates, a fitness e os algoritmos existentes NAO sao alterados.

Comandos na raiz do projeto:
  python -m unittest discover -s tests -p "test_benchmark_adaptive_mutation.py" -v
  python -m unittest discover -s tests -p "test_*.py" -v
  python -m genforge.benchmark_adaptive_mutation --seeds 5
  python -m genforge.benchmark_adaptive_mutation --seeds 100 --charts

Dependencia opcional para graficos:
  python -m pip install -e ".[charts]"

Resultados: runs/adaptive_mutation_benchmark/
  summary.json
  per_run.csv
  evolution.csv
  mean_best_fitness.png
  perfect_runs.png
  fitness_diversity.png

A segunda experiencia de controlo pode ser executada com:
  python -m genforge.benchmark_adaptive_mutation --start-seed 100 --seeds 100 --charts --output runs/adaptive_mutation_benchmark_100a199

Recomendacao: validar primeiro e NAO efetuar commit ate rever os resultados.
