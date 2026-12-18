# GenForge V2 — Fase 3: comparação experimental do crossover

## Objetivo

A Fase 3 compara o algoritmo original (sem crossover) com as versões experimentais de **crossover aritmético a 60% e a 80%**, utilizando as mesmas sementes pseudoaleatórias e o mesmo número de combates. Pretende-se perceber se o novo operador melhora a pesquisa, com resultados repetidos em vez de depender de uma única execução.

**Nenhuma regra do jogo é alterada.** O código existente de `Character`, `Hero`, `Monster`, `Battle`, `Fitness`, `genetic_algorithm.py`, `fitness_diagnostics.py` e `__main__.py` permanece intacto. A nova ferramenta chama as funções já implementadas sem mudar a sua lógica.

## Procedimento experimental

- Três estratégias: `original`, `crossover_60` e `crossover_80`.
- Por omissão, sementes inteiras de 0 a 99 (**100 execuções por estratégia**).
- Cada execução: **30 indivíduos × 51 gerações = 1 530 combates** contra Gojira clássico `[75, 60, 40, 25]`.
- Total por omissão: **3 × 100 × 1 530 = 459 000 combates**.
- Cada semente gera exatamente a **mesma população inicial G00** nas três estratégias. Um SHA-256 do conjunto de genes inicial confirma essa igualdade.
- Durante o benchmark, os **nomes dos heróis são fixados** em `BenchmarkHero` com um mock temporário; os nomes são meramente cosméticos e não influenciam o combate. Isto evita consumir números aleatórios na geração de nomes. No programa normal, nada muda.
- A mutação, o torneio, o elitismo e a fórmula de fitness mantêm-se os originais. A probabilidade de crossover é a única configuração genética alterada entre as estratégias.
- O mesmo orçamento de combates torna comparáveis os resultados. A semente igual é uma forma de emparelhar os ensaios, **não significa que as trajetórias genéticas sejam iguais** após a geração inicial.

## Métricas

A ferramenta calcula: fitness máxima final (média e mediana por estratégia), número/percentagem de execuções que alcançam `1.0`, geração média da primeira vitória perfeita **apenas entre execuções bem-sucedidas**, fitness média final, diversidade genética final, número de fitness distintas a quatro casas decimais, percentagem de vitórias na população final e tempo médio por execução. Também produz curvas médias por geração e, para cada crossover, diferenças **emparelhadas por semente** relativamente ao original (melhor/igual/pior).

**Interpretação:** não comparar diretamente a geração média do primeiro resultado perfeito sem ter em conta quantas execuções atingiram a perfeição. Não há garantia de que o crossover seja superior. A fitness pode manter patamares porque o jogo e a função de avaliação são intencionalmente os mesmos.

## Execução

Na raiz do repositório, com as dependências do projeto instaladas:

```powershell
# Validação rápida: 5 sementes por estratégia, 22 950 combates
python -m genforge.benchmark_crossover --seeds 5

# Experiência principal: 100 sementes por estratégia, 459 000 combates
python -m genforge.benchmark_crossover --seeds 100

# Experiência principal com dois gráficos PNG opcionais
python -m pip install -e ".[charts]"
python -m genforge.benchmark_crossover --seeds 100 --charts

# Testes adicionais (8), sem tocar nos testes já existentes
python -m unittest discover -s tests -p "test_benchmark_crossover.py" -v

# Bateria completa (81 testes = 73 anteriores + 8 novos)
python -m unittest discover -s tests -p "test_*.py" -v
```

## Ficheiros produzidos

Em `runs/crossover_benchmark/`:

- `per_run.csv`: uma linha por semente e estratégia, com os seus resultados, tempo e assinatura da população inicial.
- `evolution.csv`: uma linha por geração e estratégia, com a evolução média dos indicadores.
- `summary.json`: parâmetros, estatísticas e comparações emparelhadas.
- Opcional com `--charts`: `mean_best_fitness.png` e `perfect_runs.png`.

A ferramenta **não modifica nem substitui** `runs/genforge_experiment.json`. Pode-se continuar a executar normalmente `python -m genforge` e o visualizador original.

## Limitações

- Um conjunto finito de 100 sementes não demonstra superioridade universal. Os números devem ser apresentados como resultados experimentais para o adversário e orçamento escolhidos.
- A geração do nome é artificialmente constante apenas na ferramenta de benchmark; isto isola a pesquisa sem alterar os resultados de qualquer combate para uma determinada distribuição de atributos.
- A comparação de tempo depende do equipamento e da carga do sistema; os restantes resultados são reproduzíveis no mesmo ambiente e versão do código.
- O `crossover()` aritmético tende a gerar combinações intermédias: pode acelerar a convergência para certos resultados, mas também pode não facilitar a descoberta de configurações extremas.

## Alterações nesta fase

Apenas **ficheiros novos**:

1. `genforge/benchmark_crossover.py` — experiência, métricas e exportação.
2. `tests/test_benchmark_crossover.py` — oito testes, com comentários e docstrings em inglês.
3. `docs/benchmark_crossover.md` — metodologia, execução e interpretação.

O conteúdo técnico da Fase 3 deverá ser documentado como uma comparação experimental; as conclusões devem ser escritas **depois de obter os resultados medidos**.
