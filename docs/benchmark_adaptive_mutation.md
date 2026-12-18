# GenForge V2 — Benchmark da mutação adaptativa (Fase 4B)

## 1. Objetivo

Avaliar se a **mutação adaptativa** consegue ultrapassar a estagnação da procura genética, mantendo **inalteradas** as regras dos combates, as classes das personagens, a fórmula de fitness e o problema de distribuir exatamente 200 pontos pelos quatro atributos. O benchmark é uma ferramenta autónoma: não altera o funcionamento de `python -m genforge` nem substitui `runs/genforge_experiment.json`.

A comparação inclui o modo original e três alternativas experimentais:

| Estratégia | Crossover aritmético | Mutação |
| --- | --- | --- |
| `original` | Não | Fixa, até 15 pontos |
| `crossover_60` | Sim, probabilidade 0,60 | Fixa, até 15 pontos |
| `adaptive_mutation` | Não | Adaptativa, limites 15/25/45 |
| `crossover_60_adaptive` | Sim, probabilidade 0,60 | Adaptativa, limites 15/25/45 |

A mutação adaptativa utiliza o controlador já implementado: após **5 gerações consecutivas sem melhoria**, permite transferências de até **25 pontos**; após **10**, até **45 pontos**; ao descobrir uma fitness superior, regressa a **15 pontos**. Depois de obter fitness **1,0000**, permanece no limite original porque esta é a pontuação máxima da função existente.

## 2. Metodologia

- **Adversário fixo:** Gojira clássico `[75, 60, 40, 25]`, sempre simulado pelas classes originais.
- **População:** 30 genótipos por geração e exatamente **51 gerações avaliadas (G00–G50)**, ou seja, **1 530 combates por execução**, em qualquer estratégia.
- **Experiência principal:** 100 sementes inteiras de 0 a 99 × 4 configurações = **400 execuções e 612 000 combates**.
- **Reprodutibilidade:** a semente é restabelecida antes de cada configuração; todas partem da **mesma população inicial G00**, cuja impressão digital SHA-256 é verificada.
- **Nomes:** a geração aleatória de nomes é substituída, **apenas neste benchmark**, por `BenchmarkHero`. Os nomes são cosméticos e não influenciam o combate; esta prática também foi utilizada no benchmark anterior de crossover.
- **Comparação emparelhada:** a diferença de fitness é analisada **semente a semente**, em relação ao algoritmo original. A utilização da mesma semente não implica a mesma sequência de números aleatórios *depois de G00*: os operadores consomem números aleatórios de formas diferentes.
- **Mesma função de fitness:** nenhuma estratégia recebe recompensas, penalizações ou avaliações adicionais. Fitness iguais para genótipos distintos continuam a ser possíveis e são um resultado esperado da função original.

O benchmark regista melhor fitness, fitness média, primeira geração a atingir 1,0000, diversidade dos genótipos, quantidade de valores de fitness distintos a quatro casas decimais, percentagem de vitórias e contagem das transições que utilizaram mutação reforçada. A média da geração de descoberta de 1,0000 é calculada **apenas entre as execuções que tiveram sucesso**; não deve ser interpretada isoladamente como medida de rapidez entre estratégias com taxas de sucesso diferentes.

## 3. Ficheiros novos

| Ficheiro | Responsabilidade |
| --- | --- |
| `genforge/benchmark_adaptive_mutation.py` | Executa as quatro estratégias, recolhe métricas, calcula diferenças emparelhadas e exporta ficheiros. |
| `tests/test_benchmark_adaptive_mutation.py` | 12 testes que cobrem validade, reprodutibilidade, orçamento, utilização real dos operadores e exportações. |
| `docs/benchmark_adaptive_mutation.md` | Este documento de metodologia, execução e interpretação. |

**Nenhum ficheiro anterior precisa de ser substituído.** O benchmark utiliza os módulos já existentes da Fase 4 (`adaptive_mutation.py`, `genetic_algorithm.py`, `fitness_diagnostics.py` e `benchmark_crossover.py`).

## 4. Instruções de execução

Na raiz do repositório, e na branch `20261218_AAL_GenForgeV2`:

```powershell
# Testar apenas a ferramenta de benchmark nova
python -m unittest discover -s tests -p "test_benchmark_adaptive_mutation.py" -v

# Executar a bateria total (97 anteriores + 12 novos = 109)
python -m unittest discover -s tests -p "test_*.py" -v

# Verificação rápida (5 sementes, 20 execuções / 30 600 combates)
python -m genforge.benchmark_adaptive_mutation --seeds 5

# Experiência principal (0–99, 400 execuções / 612 000 combates)
python -m genforge.benchmark_adaptive_mutation --seeds 100 --charts

# Reprodução independente (100–199) em outra pasta, sem substituir a primeira
python -m genforge.benchmark_adaptive_mutation --start-seed 100 --seeds 100 --charts --output runs/adaptive_mutation_benchmark_100a199
```

Para os gráficos, instalar a dependência opcional, caso necessário:

```powershell
python -m pip install -e ".[charts]"
```

Sem especificar `--output`, os resultados são colocados na pasta **`runs/adaptive_mutation_benchmark/`**; não são alterados os ficheiros das execuções normais nem os benchmarks anteriores. A repetição do comando com o mesmo `--output` substitui apenas os ficheiros **dessa pasta de benchmark**.

## 5. Evidências geradas

| Ficheiro | Conteúdo |
| --- | --- |
| `summary.json` | Parâmetros, contagens de execuções, médias por estratégia e diferenças emparelhadas. |
| `per_run.csv` | Uma linha por semente e estratégia, com a melhor fitness, genótipo, primeira geração ótima e limites usados. |
| `evolution.csv` | Evolução da média da melhor fitness, fitness média, diversidade e vitórias em G00–G50. |
| `mean_best_fitness.png` | Evolução da média da melhor fitness por geração. |
| `perfect_runs.png` | Percentagem acumulada de execuções que atingiram fitness 1,0000. |
| `fitness_diversity.png` | Evolução média da quantidade de fitness distintas a quatro casas decimais. |

Os PNG são criados apenas com `--charts`. Todos os resultados podem ser abertos no Excel/Power BI ou tratados com Python.

## 6. Resultados de validação: sementes 0–99

O benchmark foi executado com Python 3.13 numa cópia da versão da Fase 4. **Foi usado um substituto de teste para a biblioteca de nomes não instalada neste ambiente, que é novamente neutralizada pelo próprio benchmark.** Os valores seguintes devem ser reproduzidos no computador de desenvolvimento antes de serem utilizados como evidência final de entrega.

| Indicador | Original | Crossover 60% | Mutação adaptativa | Crossover 60% + adaptativa |
| --- | ---: | ---: | ---: | ---: |
| Média da melhor fitness em G50 | 0,8180 | 0,8153 | **1,0000** | 0,9955 |
| Execuções com fitness 1,0000 | 33/100 | 32/100 | **100/100** | 98/100 |
| Genótipos distintos em G50 (média) | 25,07 | 26,71 | 25,15 | 27,29 |
| Valores de fitness distintos em G50 (média) | 17,73 | 19,12 | 10,01 | 11,04 |
| Primeira geração com fitness 1, entre sucessos (média) | 5,48 | 7,28 | 20,89 | 22,97 |

Diferença emparelhada face ao original, na mesma semente:

- **Crossover 60%:** 16 melhores, 67 iguais e 17 piores; diferença média de fitness **−0,0027**.
- **Mutação adaptativa:** 67 melhores, 33 iguais e 0 piores; diferença média **+0,1820**.
- **Crossover 60% + mutação adaptativa:** 67 melhores, 32 iguais e 1 pior; diferença média **+0,1775**.

A melhoria observada na mutação adaptativa é a **probabilidade de encontrar uma solução ótima dentro do orçamento de gerações**, e não necessariamente atingir o máximo em menos gerações entre as execuções bem-sucedidas. Depois de encontrada uma solução com fitness 1,0000, é esperado que a melhor pontuação permaneça constante devido ao elitismo.

## 7. Segunda verificação exploratória: sementes 100–199

Foi também executada uma segunda experiência, independente da primeira:

| Indicador | Original | Crossover 60% | Mutação adaptativa | Crossover 60% + adaptativa |
| --- | ---: | ---: | ---: | ---: |
| Média da melhor fitness em G50 | 0,8669 | 0,7989 | **0,9980** | **1,0000** |
| Execuções com fitness 1,0000 | 51/100 | 26/100 | **99/100** | **100/100** |

Nos **200 ensaios por estratégia** (0–199), a mutação adaptativa sem crossover atingiu fitness 1 em **199/200**, contra **84/200** no algoritmo original. Isto reforça o interesse da estratégia para o adversário e orçamento estudados, mas não garante igual desempenho noutros jogos, monstros, configurações ou números de gerações.

## 8. Relação com a unidade curricular e limitações

O estudo aplica os conceitos de **Programação Evolutiva (CP2)** — seleção por torneio, elitismo, crossover, mutação e adaptação da intensidade exploratória — e utiliza recursos da **Programação Funcional (CP1)** e de integração multiparadigma da **CP3**, como `max(..., key=lambda ...)`, geradores, funções estatísticas, módulos, processamento de JSON/CSV e visualização gráfica.

A vantagem observada depende do problema específico: o combate é determinístico e a função de fitness distingue muito claramente derrotas de vitórias em um turno. A mutação mais intensa pode conseguir ultrapassar regiões de estagnação, mas também pode produzir mais descendentes de fraco desempenho e oscilações na média populacional. Não existe garantia de ótimo global para outras experiências nem se deve modificar a fórmula apenas para criar valores numéricos mais variados.

**Conclusão:** a mutação adaptativa apresenta evidências claras de melhor capacidade de pesquisa no cenário analisado, sem alteração das regras ou pontuações originais. A combinação com crossover não apresenta uma vantagem evidente face à mutação adaptativa isolada nos primeiros 100 ensaios; é por isso importante apresentar também os resultados menos favoráveis em vez de selecionar apenas os exemplos positivos.
