GenForge V2 - Fase 4: mutacao adaptativa
Branch: 20261218_AAL_GenForgeV2

Extrair este ZIP na raiz do repositorio, preservando as pastas.

Ficheiros existentes a substituir (partindo da versao apos Fase 3):
  genforge/genetic_algorithm.py
  genforge/__main__.py

Ficheiros novos:
  genforge/adaptive_mutation.py
  tests/test_adaptive_mutation.py
  docs/adaptive_mutation.md

Todos os comentarios e docstrings de Python estao em ingles.
A documentacao esta em portugues.
Nenhum modulo de personagens, batalha ou fitness e modificado.
O programa original continua a executar-se sem argumentos adicionais.

Testes:
  python -m unittest discover -s tests -p "test_adaptive_mutation.py" -v
  python -m unittest discover -s tests -p "test_*.py" -v

Modo original:
  python -m genforge --seed 42

Modo adaptativo:
  python -m genforge --adaptive-mutation --seed 42

Modo combinado:
  python -m genforge --crossover --crossover-rate 0.6 --adaptive-mutation --seed 42

Aviso: cada execucao substitui runs/genforge_experiment.json.
Ver docs/adaptive_mutation.md para a metodologia.
