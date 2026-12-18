# GenForge V2 — Fase 2: crossover aritmético opcional

## 1. Objetivo

Implementar o operador **crossover**, relacionado com a programação evolutiva (CP2) da UC de Programação Avançada, sem alterar a lógica e as regras do jogo. A implementação original **continua a ser o modo predefinido**; o crossover é ativado explicitamente para experimentação.

Mantêm-se as classes e regras do combate, o Gojira clássico, as duas fórmulas de fitness, a população de 30 indivíduos, os dois melhores preservados por elitismo, a seleção por torneio de três candidatos, a mutação original, as 51 gerações avaliadas (1 530 combates) e os indicadores de diagnóstico introduzidos na Fase 1.

## 2. Funcionamento do crossover

A nova função `crossover(parent_a, parent_b)` recebe **dois genótipos válidos**. Utiliza uma combinação aritmética dos atributos, respeitando o orçamento de 200 pontos:

1. Reserva os mínimos obrigatórios `[50, 1, 1, 1]`, deixando **147 pontos livres** para distribuir.
2. Escolhe um peso aleatório `w` entre 0 e 1 e calcula os pontos livres de cada atributo como `w × excedente_A + (1 − w) × excedente_B`.
3. Converte os valores em inteiros por arredondamento por defeito e distribui os pontos em falta pelos maiores restos fracionários (*largest remainder method*).
4. Devolve um novo genótipo com **quatro atributos inteiros**, soma **exatamente 200**, mínimos respeitados e **sem alterar os progenitores**.

Esta estratégia permite combinar características de dois indivíduos sem modificar os atributos permitidos pelo simulador.

## 3. Integração no algoritmo genético

A função existente `next_generation()` aceita agora os parâmetros opcionais `use_crossover=False` e `crossover_rate=0.8`.

- **Modo original:** seleciona um progenitor por torneio e aplica `mutate()`, exatamente como anteriormente. Quando o crossover está desligado, não são efetuados sorteios adicionais.
- **Modo experimental:** para cada uma das 28 posições não reservadas às elites, o algoritmo decide aleatoriamente se aplica crossover de acordo com a probabilidade definida. Se o aplicar, seleciona um segundo progenitor por torneio, combina-os e aplica a **mesma mutação original** ao descendente. Nos restantes casos, mantém a reprodução por um só progenitor e mutação.
- **Elitismo:** as duas melhores configurações continuam a ser copiadas sem alterações para a geração seguinte.

**Importante:** o crossover **não modifica as fórmulas da fitness**. Por isso, não faz desaparecer automaticamente pontuações iguais nem garante que a pesquisa encontre o ótimo global. Pretende-se testar se um operador adicional melhora a exploração das soluções.

## 4. Ficheiros alterados / criados

| Ficheiro | Antes | Depois |
|---|---|---|
| `genforge/genetic_algorithm.py` | Seleção por torneio, elitismo e mutação. | Nova função `crossover()`; utilização **opcional** em `next_generation()`. |
| `genforge/__main__.py` | Execução predefinida, métricas da Fase 1 e exportação JSON. | Opções `--crossover`, `--crossover-rate` e `--seed`; registo do modo nos parâmetros JSON. |
| `tests/test_crossover.py` | Inexistente. | 14 testes documentados sobre crossover e compatibilidade com o modo original. |
| `docs/crossover.md` | Inexistente. | Esta documentação da implementação e das decisões. |

**Não são alterados** `battle.py`, `fitness.py`, `character.py`, `hero.py`, `monster.py`, os testes existentes ou o visualizador.

## 5. Como executar

Executar na raiz do repositório, na branch `20261218_AAL_GenForgeV2`:

```powershell
# Algoritmo original (sem crossover)
python -m genforge

# Algoritmo experimental: crossover em cerca de 80% dos descendentes não elite
python -m genforge --crossover

# Algoritmo experimental com outra probabilidade
python -m genforge --crossover --crossover-rate 0.6

# Usar uma seed igual para comparar duas execuções
python -m genforge --seed 42
python -m genforge --crossover --seed 42

# Testar exclusivamente a nova funcionalidade
python -m unittest discover -s tests -p "test_crossover.py" -v

# Executar a bateria completa, incluindo os testes da Fase 1
python -m unittest discover -s tests -p "test_*.py" -v
```

O JSON inclui agora `random_seed`, `crossover_enabled` e `crossover_rate` nos parâmetros. **Cada execução substitui** `runs/genforge_experiment.json`; guardar uma cópia antes de executar a configuração seguinte se for necessário comparar os históricos.

## 6. Validação e avaliação experimental

Foram criados testes para verificar: conservação dos 200 pontos, mínimos e tipos inteiros; ausência de alterações nos progenitores; arredondamento; pesos extremos; rejeição de genótipos inválidos; ativação/desativação do crossover; preservação das elites e validação da probabilidade. A bateria existente da Fase 1 continua aplicável.

Para perceber se existe uma melhoria *real*, comparar **múltiplas sementes**, mantendo 30 indivíduos, 51 gerações e o mesmo número de combates. Indicadores recomendados: percentagem de execuções com fitness 1,0000, geração da primeira solução perfeita, melhor fitness final média, diversidade genética, diversidade das pontuações e tempo de execução. **Uma única execução não permite concluir que o crossover é superior.**

## 7. Decisões e relação com a UC

O crossover aritmético foi escolhido por se adequar a quatro atributos inteiros sujeitos a uma soma fixa; a atribuição por maiores restos permite conservar os pontos sem recorrer a regras de combate adicionais. A implementação aplica **programação evolutiva (CP2)**; utiliza estruturas de dados, funções, `sorted()` com `lambda` e operações sobre listas relacionadas com **programação funcional (CP1)**; e permanece integrada na aplicação multiparadigma e modular (**CP3**).

A proposta e o código desta fase foram preparados com **apoio de IA**, devendo ser revistos, executados e validados pelo grupo antes de serem integrados no repositório. Os comentários e as docstrings do código estão em inglês, segundo a convenção do projeto.
