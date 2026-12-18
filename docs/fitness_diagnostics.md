# GenForge V2 — Fase 1: diagnóstico da distribuição de fitness

## Objetivo

Investigar a observação feita na apresentação: diferentes genótipos podem receber a mesma pontuação de fitness, formando patamares (*fitness plateaus*). Antes de alterar a avaliação ou introduzir novos operadores evolutivos, registam-se indicadores quantitativos sobre a distribuição de fitness em cada geração.

## Alterações implementadas

- **Novo módulo:** `genforge/fitness_diagnostics.py`, com a função `analyze_fitness_distribution(results)`.
- **Integração de observabilidade:** `genforge/__main__.py` acrescenta indicadores ao terminal e ao histórico JSON, sob a chave `fitness_diagnostics`.
- **Novos testes:** `tests/test_fitness_diagnostics.py`, com sete testes de valores repetidos, precisão de apresentação, dispersão, classificação de vitórias e ausência de alterações aos dados de entrada.

### Indicadores

| Campo | Significado |
|---|---|
| `unique_fitness_4dp` | Quantidade de pontuações distintas depois da formatação com quatro casas decimais, como no terminal original. |
| `most_common_fitness_4dp` | Fitness que aparece mais vezes, à precisão apresentada. |
| `most_common_fitness_count` | Quantidade de indivíduos que partilham a fitness mais frequente. |
| `best_fitness_4dp_count` | Quantidade de indivíduos com a mesma fitness **apresentada** que o melhor. |
| `fitness_std_dev` | Desvio-padrão populacional das pontuações, calculado sem arredondamento prévio. |
| `victory_count` | Número de vitórias inferido da pontuação, de acordo com a fórmula atual. |
| `victory_percentage` | Percentagem de indivíduos vencedores na população. |

**Nota metodológica:** as contagens de igualdade usam **quatro casas decimais** para estudar a repetição visível nas saídas do programa. Duas pontuações que aparecem iguais podem diferir em precisão completa. O desvio-padrão, por isso, utiliza valores não arredondados. O número de vitórias é inferido de `fitness > 0.5`, o que só é válido porque a fórmula **atual** separa derrotas (abaixo de 0,5) e vitórias (acima de 0,5).

## Elementos que NÃO foram alterados

A lógica e as regras dos combates, as classes de personagens, os pesos e as fórmulas da fitness, a geração da população, a seleção por torneio, o elitismo e a mutação. Continuam a ser avaliadas 51 populações de 30 indivíduos contra o Gojira clássico, num total de 1 530 combates. Os campos anteriormente gravados no JSON mantêm-se.

## Execução

Na raiz do repositório, após integrar estes ficheiros na branch experimental:

```cmd
python -m unittest discover -s tests -p "test_fitness_diagnostics.py" -v
python -m unittest discover -s tests -p "test_*.py" -v
python -m genforge
```

A execução mostrará também o número de fitness distintas, o desvio-padrão e o número de indivíduos com a fitness mais frequente. No ficheiro `runs/genforge_experiment.json`, cada geração terá um novo objeto `fitness_diagnostics`.

## Interpretação para a melhoria seguinte

Se houver muitos genótipos diferentes, mas poucas pontuações distintas, isso confirma empiricamente a existência de patamares de fitness na população. Uma pontuação máxima que fique constante após atingir 1,0000 também é esperada devido ao limite da fórmula e ao elitismo. Estes diagnósticos permitem decidir se vale a pena experimentar um operador de crossover ou uma avaliação alternativa, sem fazer alterações prematuras à lógica do jogo.
