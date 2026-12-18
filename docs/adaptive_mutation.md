# GenForge V2 — Fase 4: Mutação adaptativa

## Objetivo

Experimentar uma estratégia para escapar a períodos de estagnação da melhor *fitness*, **sem alterar as regras de combate, a função de fitness, a população, o número de gerações ou o algoritmo genético original por predefinição**. A funcionalidade é ativada exclusivamente com `--adaptive-mutation`.

## Motivação

Os benchmarks da Fase 3 revelaram que uma parte das execuções termina com a configuração `[50, 78, 47, 25]`, com fitness de aproximadamente `0.7283`, apesar de existirem combinações que atingem `1.0000`. O crossover aritmético introduziu diversidade, mas, na comparação de 100 sementes realizada anteriormente, não melhorou a fitness máxima média.

Uma solução extrema como `[50, 117, 8, 25]` tem **mais 39 pontos de ataque** do que `[50, 78, 47, 25]`. Com mutações limitadas a 15 pontos, uma passagem direta entre estas regiões é impossível. Uma transferência maior, quando a pesquisa estagna, pode permitir explorar novas configurações sem alterar a mecânica do combate.

## Estratégia implementada

A classe `AdaptiveMutationController` observa **a melhor fitness em cada geração**, não os genes, o nome do herói ou a fitness média. Conta quantas gerações avaliadas consecutivas passaram sem que essa melhor pontuação aumentasse.

| Situação observada | Máximo transferível por mutação |
| --- | ---: |
| Primeiro resultado ou até 4 gerações consecutivas sem melhoria | 15 pontos (original) |
| 5 a 9 gerações consecutivas sem melhoria | 25 pontos |
| 10 ou mais gerações consecutivas sem melhoria | 45 pontos |
| Quando a melhor fitness melhora | regressa a 15 pontos |
| Quando atinge `1.0000` | mantém 15 pontos, porque já atingiu o máximo |

**Atenção:** o limite é uma intensidade *máxima*, não uma transferência obrigatória. `mutate()` continua a escolher dois atributos diferentes, a transferir uma quantidade aleatória entre 1 e o máximo aplicável e a respeitar os mínimos `[50, 1, 1, 1]` e a soma 200. Se o atributo de origem não tiver pontos disponíveis, não há transferência.

A opção de crossover mantém-se independente; podem ser usadas ambas as funcionalidades em conjunto, mas não é necessário fazê-lo.

## Implementação

- `genforge/adaptive_mutation.py` — controlador de estagnação e escolha da intensidade, sem dependência do combate.
- `genforge/genetic_algorithm.py` — `mutate(parent_genotype, max_mutation=MAX_MUTATION)` e `next_generation(..., mutation_limit=MAX_MUTATION)` aceitam um limite opcional; a chamada anterior sem argumentos adicionais conserva a lógica e os sorteios pseudoaleatórios originais.
- `genforge/__main__.py` — nova opção `--adaptive-mutation`, observação por geração e registo dos campos adicionais **apenas quando a opção está ativada**.
- `tests/test_adaptive_mutation.py` — 16 testes documentados que validam limiares, reinício por melhoria, limite do doador, integridade dos progenitores, compatibilidade e exportação JSON.

## Execução

Na branch `20261218_AAL_GenForgeV2`, a partir da raiz do projeto:

```powershell
python -m unittest discover -s tests -p "test_adaptive_mutation.py" -v
python -m unittest discover -s tests -p "test_*.py" -v
```

Comparação controlada entre o original, a mutação adaptativa e a combinação de operadores (executar **cada comando separadamente**):

```powershell
python -m genforge --seed 42
python -m genforge --adaptive-mutation --seed 42
python -m genforge --crossover --crossover-rate 0.6 --adaptive-mutation --seed 42
```

Uma execução adaptativa inclui no ecrã os indicadores `Mutation max` e `Stagnation`. O histórico exportado em `runs/genforge_experiment.json` acrescenta por geração a chave `adaptive_mutation`, e os parâmetros da experiência incluem os limiares utilizados. Sem a opção, os campos antigos do JSON e a apresentação no terminal não mudam.

**Nota:** cada execução normal substitui `runs/genforge_experiment.json`; deve guardar-se uma cópia antes da execução seguinte se for necessário comparar os resultados.

## Critérios de avaliação científica

Comparar um número suficiente de sementes iguais entre estratégias e medir: (1) fitness máxima média na G50, (2) frequência de fitness `1.0000`, (3) geração da primeira solução perfeita, (4) diversidade de genótipos/fitness e (5) custo de execução. Os valores 15/25/45 e os limiares 5/10 são **hiperparâmetros experimentais**: não existe garantia de melhoria e não devem ser considerados ótimos sem comparação sistemática.

A mutação adaptativa não elimina os patamares da função de fitness. Pretende antes **melhorar a capacidade de pesquisa** para encontrar soluções superiores quando a evolução não avança. A função de fitness e o booleano `hero_won` continuam exatamente iguais.
