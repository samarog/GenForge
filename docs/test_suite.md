# GenForge — Registo de alterações e validação

> **Nota de atualização — 14/12/2026:** Este documento conserva o histórico das intervenções realizadas na estrutura inicial do projeto. As referências a ficheiros Python na raiz, comandos antigos, caminhos `results/`, branches e estados de commits abaixo devem ser interpretados no contexto em que foram registados; não descrevem necessariamente a organização atual do repositório. O PR #2 (`20261214_AAL`) foi integrado na `master` e a estrutura passou a utilizar o pacote `genforge/`, a pasta `runs/` para novas experiências e `reference/` para evidências de referência. Os comandos atuais são `python -m genforge`, `python -m genforge.results_visualizer` e `python -m unittest discover -s tests -p "test_*.py" -v`. Em 14/12/2026, a bateria completa foi executada no ambiente local com **52 testes aprovados**, sem falhas nem erros, após a inclusão de dois testes de validação de tipos. Consulte a entrada final para o detalhe desta atualização.

**Data:** 14/12/2026  
**Branch de trabalho:** `20261214_AAL`  
**Commit de referência antes das alterações:** `9f00ca2` (`add benchmark tests and report`)  
**Ambiente de validação:** Windows · Python 3.13.17  
**Responsável pela integração e execução local:** André  
**Assistência técnica e documental:** ChatGPT  
**Estado:** alterações testadas localmente; commit da branch por realizar

## 1. Resumo das intervenções

Nesta sessão foram corrigidas as anotações de tipo necessárias à compatibilidade com Python 3.13 e criados testes unitários para quatro componentes do GenForge. A implementação dos testes não exigiu alterações à lógica dos módulos de combate, fitness ou algoritmo genético.

| Componente | Ficheiro | Intervenção | Validação |
|---|---|---|---|
| Classe base | `character.py` | Correção de uma referência antecipada (*forward reference*) | Importação bem-sucedida |
| Personagens | `tests/test_character.py` | 9 testes de criação, atributos, danos e abstração | 9/9 aprovados |
| Combate | `tests/test_battle.py` | 8 testes das regras de combate | 8/8 aprovados |
| Fitness | `tests/test_fitness.py` | 11 testes de cálculo e validação de pontuações | 11/11 aprovados |
| Algoritmo genético | `tests/test_genetic_algorithm.py` | 11 testes de geração, seleção, mutação e elitismo | 11/11 aprovados |
| Dependência externa | Ambiente Python | Diagnóstico de importação de `FantasyNameGenerator` | Importação deixou de bloquear a bateria de testes |

**Resultado final confirmado:** **39 testes aprovados, 0 falhas, 0 erros**, em **0,018 segundos**.

> **Âmbito da validação:** estes resultados confirmam os comportamentos cobertos pelos testes; não garantem que todo o projeto esteja isento de erros. Os resultados foram obtidos no ambiente local do estudante.

---

## 2. Correção de compatibilidade — `character.py`

**Objetivo.** Corrigir o erro de importação da classe abstrata `Character` em Python 3.13.17.

**Problema identificado.** A anotação `target: Character`, no método `attack_target()`, era avaliada durante a definição da própria classe e originava:

```text
NameError: name 'Character' is not defined
```

**Alteração realizada.** Foi usada uma referência antecipada (*forward reference*), mantendo o comportamento do método:

```diff
-    def attack_target(self, target: Character, multiplier: float = 1) -> None:
+    def attack_target(self, target: "Character", multiplier: float = 1) -> None:
```

**Validação executada:**

```cmd
python -c "from character import Character; print('Character OK')"
python -c "from hero import Hero; from monster import Monster; print('Hero e Monster OK')"
```

**Resultados observados:** `Character OK` e `Hero e Monster OK`.

**Conceitos da UC:** programação orientada a objetos, classes abstratas, anotações de tipos e referências antecipadas.

**Estado:** concluído e validado.

---

## 3. Testes unitários — `tests/test_character.py`

**Objetivo.** Verificar as regras fundamentais das classes `Character`, `Hero` e `Monster`.

**Implementação.** Foi criada a classe `TestCharacter`, derivada de `unittest.TestCase`, com `setUp()` para preparar um novo herói antes de cada teste. O ficheiro inclui comentários e *docstrings* em inglês.

| Teste | Comportamento validado |
|---|---|
| `test_create_valid_hero` | Criação de um herói válido e soma de 200 pontos |
| `test_create_valid_monster` | Criação de um monstro válido e identificação do papel |
| `test_total_points_must_be_200` | Rejeição de uma distribuição com total diferente de 200 |
| `test_attributes_must_be_positive` | Rejeição de atributos que violam os mínimos implementados |
| `test_take_damage` | Redução correta dos pontos de vida |
| `test_hp_cannot_be_negative` | Limite inferior de HP igual a zero |
| `test_negative_damage_raises` | Rejeição de danos negativos |
| `test_alive_property` | Estado vivo/morto conforme o HP |
| `test_abstract_character_cannot_be_instantiated` | Impedimento de instanciar diretamente a classe abstrata |

**Validação:** execução da bateria de testes com descoberta automática do `unittest`.

- Testes deste módulo: **9 aprovados**, sem falhas ou erros.
- Primeira execução da bateria: **9 testes**, **0,003 s**, resultado `OK`.

**Conceitos da UC:** `unittest`, herança, classes abstratas, polimorfismo, exceções e asserções.

**Estado:** concluído e validado.

---

## 4. Testes unitários — `tests/test_battle.py`

**Objetivo.** Validar as regras de combate por turnos implementadas em `battle.py`.

**Implementação.** Foi criada a classe `TestBattle`, derivada de `unittest.TestCase`, com `setUp()` para garantir personagens independentes em cada teste. Para verificar a apresentação de mensagens, utilizam-se `io.StringIO` e `redirect_stdout`. O ficheiro inclui comentários e *docstrings* em inglês.

| Teste | Comportamento validado |
|---|---|
| `test_initial_state` | Início no turno zero e armazenamento do HP inicial |
| `test_hero_attacks_first_when_speed_is_equal` | Prioridade do herói no empate de velocidade |
| `test_faster_monster_attacks_first` | Prioridade do monstro mais rápido |
| `test_double_speed_grants_extra_attack` | Ataque adicional quando a velocidade é pelo menos o dobro |
| `test_fatigue_affects_hero_from_turn_ten` | Aplicação da fadiga a partir do décimo turno |
| `test_silent_simulation_does_not_print` | Ausência de saída com `verbose=False` |
| `test_verbose_simulation_prints_turns` | Apresentação dos turnos com `verbose=True` |
| `test_no_battle_if_hero_is_already_dead` | Não inicia combate com o herói previamente derrotado |

**Validação:**

- Testes deste módulo: **8 aprovados**, sem falhas ou erros.
- Primeira execução conjunta de `Character` e `Battle`: **17 testes**, **0,006 s**, resultado `OK`.
- Não foram necessárias alterações à lógica de `battle.py`.

**Conceitos da UC:** testes unitários, herança, `setUp()`, asserções, gestores de contexto e redirecionamento de fluxos.

**Estado:** concluído e validado.

---

## 5. Testes unitários — `tests/test_fitness.py`

**Objetivo.** Validar as regras de atribuição de fitness, incluindo a valorização de vitórias, duração dos combates, HP restante e danos provocados em derrotas.

**Implementação.** Foi criada a classe `TestFitness`, derivada de `unittest.TestCase`, com 11 testes e documentação do código em inglês.

| Teste | Comportamento validado |
|---|---|
| `test_victory_scores_higher_than_defeat` | Vitórias obtêm fitness superior a derrotas válidas |
| `test_faster_victory_has_higher_fitness` | Uma vitória mais rápida é valorizada |
| `test_more_remaining_hp_improves_equal_turn_victories` | Mais HP restante melhora uma vitória com igual duração |
| `test_more_damage_improves_defeat_fitness` | Mais danos ao monstro melhoram a fitness numa derrota |
| `test_defeat_without_damage_scores_zero` | Derrota sem danos ao monstro recebe fitness zero |
| `test_one_turn_victory_with_full_hp_scores_one` | Vitória em um turno sem perda de HP recebe fitness máxima |
| `test_fitness_is_between_zero_and_one` | Resultados nos cenários analisados permanecem em [0, 1] |
| `test_zero_and_negative_turns_are_rejected` | Duração não positiva é rejeitada |
| `test_nonpositive_initial_hp_is_rejected` | HP inicial inválido é rejeitado |
| `test_invalid_hero_remaining_hp_is_rejected` | HP restante inválido do herói é rejeitado |
| `test_invalid_monster_remaining_hp_is_rejected` | HP restante inválido do monstro é rejeitado |

**Validação:**

```cmd
python -m unittest discover -s tests -p "test_fitness.py" -v
```

- Testes deste módulo: **11 aprovados**, sem falhas ou erros (**0,004 s**).
- Execução conjunta de `Character`, `Battle` e `Fitness`: **28 testes**, **0,007 s**, resultado `OK`.
- Não foram necessárias alterações à lógica de `fitness.py`.

**Conceitos da UC:** `unittest`, validação de dados, exceções, comparação numérica e asserções, incluindo `assertAlmostEqual`.

**Estado:** concluído e validado.

---

## 6. Dependência externa — `FantasyNameGenerator`

**Objetivo.** Identificar a causa de uma falha de importação surgida ao adicionar os testes do algoritmo genético.

**Erro observado:**

```text
ModuleNotFoundError: No module named 'FantasyNameGenerator'
```

O erro surgiu porque `genetic_algorithm.py` importa `FantasyNameGenerator.DnD.Halfling`. Na tentativa inicial de execução da bateria, os 28 testes anteriormente existentes passaram, mas o módulo `test_genetic_algorithm.py` não chegou a carregar (resultado global: **29 testes reportados, 1 erro de importação**).

**Procedimento indicado:** instalar a dependência declarada no README:

```cmd
python -m pip install FantasyNameGenerator==0.0.6
```

**Resultado confirmado:** numa execução posterior, o módulo pôde ser importado e os testes genéticos foram executados com sucesso. **Não foi fornecido nesta conversa o comando de instalação nem a versão efetivamente instalada**, pelo que não se regista a instalação específica como evidência verificada.

**Alterações ao código de produção:** nenhuma por causa desta dependência.

**Estado:** bloqueio de importação ultrapassado no ambiente local; versão instalada por confirmar se necessária para a entrega.

---

## 7. Testes unitários — `tests/test_genetic_algorithm.py`

**Objetivo.** Verificar as operações de geração de indivíduos, avaliação, mutação, seleção por torneio, elitismo e criação de novas gerações.

**Implementação.** Foi criada a classe `TestGeneticAlgorithm`, derivada de `unittest.TestCase`. O ficheiro contém 11 testes, com comentários e *docstrings* em inglês.

| Teste | Comportamento validado |
|---|---|
| `test_batch_generator_has_requested_size` | Geração de uma população com o tamanho pedido |
| `test_zero_sized_batch_is_empty` | População vazia quando é solicitado tamanho zero |
| `test_gene_generator_respects_all_constraints` | Validade dos genótipos gerados e soma de 200 pontos |
| `test_evaluate_population_returns_fitness_for_each_individual` | Avaliação de fitness para cada indivíduo |
| `test_mutation_does_not_modify_the_parent` | Preservação do genótipo original após mutação |
| `test_mutation_keeps_genotype_when_donor_is_at_minimum` | Respeito pelos mínimos quando um gene não pode doar pontos |
| `test_mutation_preserves_constraints` | Preservação das restrições após mutações repetidas |
| `test_mutation_transfers_points_between_two_genes` | Transferência de pontos sem alterar o total |
| `test_tournament_selects_best_sampled_individual` | Seleção do indivíduo mais apto no torneio amostrado |
| `test_next_generation_copies_the_two_best_elites` | Preservação dos dois melhores genótipos, sem partilha de listas |
| `test_next_generation_preserves_size_and_validity` | Tamanho e validade da nova população |

**Validação:**

```cmd
python -m unittest discover -s tests -p "test_*.py" -v
```

- Testes deste módulo: **11 aprovados**, sem falhas ou erros.
- Execução global: **39 testes**, **0,018 s**, resultado `OK`.
- Não foram necessárias alterações à lógica de `genetic_algorithm.py`.

**Conceitos da UC:** algoritmos genéticos, estruturas de dados, mutação, seleção, elitismo, invariantes, testes unitários e independência entre objetos.

**Estado:** concluído e validado.

---

## 8. Histórico de validação local

| Ordem | Bateria executada | Aprovados | Erros | Tempo | Resultado |
|---:|---|---:|---:|---:|---|
| 1 | Character | 9 | 0 | 0,003 s | OK |
| 2 | Character + Battle | 17 | 0 | 0,006 s | OK |
| 3 | Fitness (isolado) | 11 | 0 | 0,004 s | OK |
| 4 | Character + Battle + Fitness | 28 | 0 | 0,007 s | OK |
| 5 | Bateria com algoritmo genético, sem dependência disponível | 28 + 1 erro de importação | 1 | 0,008 s | ERROR |
| 6 | Character + Battle + Fitness + Genetic Algorithm | 39 | 0 | 0,018 s | OK |

**Comando final utilizado:**

```cmd
python -m unittest discover -s tests -p "test_*.py" -v
```

**Saída final confirmada:**

```text
Ran 39 tests in 0.018s

OK
```

---

## 9. Documentação, contributos e limitações

### Documentação do código

Os ficheiros de testes foram preparados com comentários e *docstrings* **em inglês**, de forma consistente com o código do projeto. Este registo de alterações é mantido **em português**, para facilitar a explicação do desenvolvimento e da validação no contexto académico.

### Contributos e assistência de IA

- **André:** integração dos ficheiros na branch `20261214_AAL`, aplicação da correção em `character.py`, execução local dos comandos e confirmação dos resultados.
- **ChatGPT:** identificação e explicação da correção de compatibilidade, proposta e documentação das baterias de testes, interpretação dos erros e apoio à organização deste registo.
- **Colegas do grupo:** implementação prévia das classes e dos algoritmos de produção; as funcionalidades existentes não foram reatribuídas ao responsável pelos testes.

### Limitações desta intervenção

- Os 39 testes cobrem cenários específicos e não substituem testes de integração mais amplos, benchmarks repetidos ou análise estatística.
- Não foi confirmada nesta sessão a versão exata da dependência `FantasyNameGenerator` instalada no ambiente local.
- Este documento regista os resultados enviados pelo estudante; não constitui evidência de execução independente no repositório remoto nem de que as alterações já tenham sido integradas em `master`.

### Próximas atividades previstas

1. Rever o estado do Git, preparar os ficheiros desta intervenção e criar o primeiro commit da branch.
2. Implementar exportação estruturada dos resultados das experiências para JSON.
3. Criar gráficos da evolução genética com base nos resultados exportados.
4. Validar a comparação com pesquisa aleatória e consolidar a documentação final.

**Estado global da intervenção de 14/12/2026:** **concluída e validada localmente; commit pendente**.


## 14/12/2026 — Implementação e testes do módulo de exportação JSON

**Responsável:** André, com assistência do ChatGPT  
**Branch:** `20261214_AAL`  
**Ambiente:** Python 3.13.17  
**Estado:** Módulo desenvolvido e validado; integração no algoritmo genético pendente.

### 1. Objetivo

Desenvolver um módulo independente para exportar os resultados das experiências do algoritmo genético para ficheiros JSON.

Esta funcionalidade permitirá conservar o histórico das gerações, analisar a evolução da fitness e utilizar posteriormente os dados na construção de gráficos e relatórios.

### 2. Ficheiros desenvolvidos

- `results_exporter.py` — Módulo responsável pela exportação dos resultados para JSON.
- `tests/test_results_exporter.py` — Testes unitários de validação da exportação.

### 3. Implementação

Foi implementada a função `export_results()`, que recebe os resultados das gerações, os parâmetros da experiência e o caminho do ficheiro de destino.

A função utiliza a biblioteca `json` para serializar os dados e `pathlib.Path` para gerir os caminhos e criar automaticamente os diretórios necessários.

A exportação utiliza codificação UTF-8 e formatação indentada, permitindo preservar caracteres especiais e facilitar a leitura dos ficheiros.

### 4. Testes realizados

Foram implementados quatro testes unitários:

1. `test_export_creates_valid_json` — Verifica a criação de um ficheiro JSON válido e a integridade dos dados.
2. `test_export_creates_missing_directories` — Confirma a criação automática dos diretórios necessários.
3. `test_export_preserves_unicode` — Verifica a preservação de caracteres Unicode.
4. `test_export_supports_empty_results` — Valida a exportação de listas de resultados vazias.

### 5. Resultados

Foi executado o comando:

`python -m unittest discover -s tests -p "test_*.py" -v`

**Resultados confirmados:**

| Componente | Testes aprovados |
|---|---:|
| Character | 9 |
| Battle | 8 |
| Fitness | 11 |
| Genetic Algorithm | 11 |
| Results Exporter | 4 |
| **Total** | **43** |

- Falhas: 0
- Erros: 0
- Tempo de execução: 0,026 segundos
- Resultado final: OK

### 6. Conceitos de Programação Avançada

Esta implementação permite demonstrar:

- Modularização de código Python;
- Funções com parâmetros e valores de retorno;
- Manipulação de listas e dicionários;
- Leitura e escrita de ficheiros;
- Serialização de dados em JSON;
- Gestão de caminhos com `pathlib`;
- Context managers com `with`;
- Tratamento de caracteres Unicode;
- Testes unitários com `unittest`.

### 7. Conclusão

O módulo de exportação foi desenvolvido e validado através de testes automáticos.

A sua implementação independente permite reutilizar a funcionalidade sem modificar as regras do sistema de combate ou o cálculo da fitness.

A integração com o ciclo de evolução genética será realizada numa etapa posterior.


## 14/12/2026 — Integração e validação da exportação JSON no algoritmo genético

**Responsável:** André, com assistência do ChatGPT  
**Branch:** `20261214_AAL`  
**Ficheiros envolvidos:** `genetic_algorithm.py`, `results_exporter.py` e `tests/test_results_exporter.py`  
**Ambiente:** Python 3.13.17

### 1. Objetivo

Integrar o módulo de exportação JSON no ciclo principal do algoritmo genético, permitindo guardar os resultados de todas as gerações para posterior análise estatística e representação gráfica.

### 2. Implementação

Foi acrescentada ao ficheiro `genetic_algorithm.py` a lista `generation_history`, responsável por armazenar as estatísticas produzidas durante a evolução genética.

Para cada geração são registados:

- Número da geração;
- Nome do melhor herói;
- Genótipo do melhor indivíduo;
- Melhor valor de fitness;
- Fitness média da população;
- Número de genótipos distintos;
- Dimensão da população.

Após a conclusão da evolução, os resultados são exportados através da função `export_results()`, implementada no módulo independente `results_exporter.py`.

O ficheiro gerado é `results/genforge_experiment.json`.

### 3. Problema identificado e correção

Durante a primeira integração, verificou-se que a função `export_results()` estava posicionada dentro do ciclo `for` responsável pela evolução das populações.

Consequentemente, o programa realizava 51 operações de exportação, reescrevendo repetidamente o mesmo ficheiro.

Para resolver o problema, o bloco de exportação foi deslocado para fora do ciclo, mantendo-se dentro do bloco principal de execução.

Esta alteração permitiu executar a exportação apenas uma vez, depois da geração G50.

Não foram modificadas as funções de geração, seleção, mutação, elitismo ou cálculo de fitness.

### 4. Validação da implementação

Após a correção, o programa foi executado através do comando:

`python genetic_algorithm.py`

A execução apresentou as gerações G00 a G50 e apenas uma mensagem de exportação, no final.

Foi posteriormente executada a bateria completa de testes:

`python -m unittest discover -s tests -p "test_*.py" -v`

**Resultados confirmados:**

| Componente | Testes aprovados |
|---|---:|
| Character | 9 |
| Battle | 8 |
| Fitness | 11 |
| Genetic Algorithm | 11 |
| Results Exporter | 4 |
| **Total** | **43** |

**Falhas:** 0  
**Erros:** 0  
**Tempo de execução:** 0,032 segundos  
**Resultado final:** OK

### 5. Resultados da experiência

Na execução realizada após a correção, foram obtidos os seguintes resultados:

| Indicador | Resultado |
|---|---|
| População | 30 indivíduos |
| Gerações avaliadas | 51 |
| Melhor fitness inicial | 0,7114 |
| Melhor fitness final | 0,7283 |
| Fitness média inicial | 0,2105 |
| Fitness média final | 0,6842 |
| Geração da melhor solução | G13 |
| Melhor genótipo | [50, 78, 47, 25] |
| Diversidade na geração final | 27/30 |

A melhor fitness aumentou durante as primeiras gerações e estabilizou na geração 13.

A fitness média apresentou uma melhoria global, embora com oscilações entre gerações.

Estes resultados correspondem a uma execução específica, sem semente aleatória fixa, e não devem ser interpretados como resultados estatísticos definitivos.

### 6. Conceitos de Programação Avançada

Esta intervenção demonstra a utilização de estruturas de dados, ciclos, funções, modularização, serialização JSON, leitura e escrita de ficheiros e testes automáticos.

A integração também permite preparar a análise quantitativa do comportamento do algoritmo genético.

### 7. Conclusão

A integração da exportação JSON foi executada com sucesso.

O algoritmo passou a guardar as estatísticas das gerações num ficheiro estruturado, permitindo a sua posterior utilização em análises e representações gráficas.

A correção da indentação eliminou as exportações repetidas e manteve o funcionamento anteriormente validado pelos testes unitários.

A verificação final da sequência completa de gerações no JSON gerado após esta correção será registada separadamente.

**Estado:** Implementação funcional e testes aprovados.



## 14/12/2026 — Implementação e validação da visualização gráfica dos resultados

**Responsável:** André, com assistência do ChatGPT  
**Branch:** `20261214_AAL`  
**Ambiente:** Python 3.13.17  
**Biblioteca:** Matplotlib 3.11.2  
**Estado:** Implementação concluída; análise visual dos gráficos pendente.

### 1. Objetivo

Desenvolver um módulo independente para representar graficamente os resultados obtidos durante a execução do algoritmo genético.

Esta funcionalidade pretende facilitar a análise da evolução da fitness, da diversidade genética e da distribuição dos atributos das personagens ao longo das gerações.

### 2. Ficheiros desenvolvidos

- `results_visualizer.py` — Módulo responsável pela leitura dos resultados em JSON e pela geração dos gráficos.
- `tests/test_results_visualizer.py` — Módulo de testes unitários para validar a leitura dos dados e a criação dos ficheiros gráficos.

### 3. Implementação

Foi utilizada a biblioteca Matplotlib para produzir três representações gráficas independentes.

**Gráfico 1 — Evolução da fitness**

Representa a melhor fitness e a fitness média da população em cada geração.

Permite identificar períodos de melhoria, oscilações e possíveis situações de estagnação.

**Gráfico 2 — Diversidade genética**

Representa o número de genótipos distintos existentes em cada geração.

Permite analisar a diversidade da população durante o processo evolutivo.

**Gráfico 3 — Evolução dos atributos**

Apresenta a evolução dos quatro atributos do melhor indivíduo: HP, ataque, defesa e velocidade.

Permite observar alterações na distribuição dos 200 pontos ao longo das gerações.

### 4. Testes unitários

Foram implementados sete testes para validar:

1. Rejeição de experiências sem gerações.
2. Criação dos três ficheiros PNG.
3. Preservação do conteúdo original do JSON.
4. Rejeição de JSON malformado.
5. Leitura correta dos registos das gerações.
6. Tratamento de ficheiros JSON inexistentes.
7. Validação da presença das métricas obrigatórias.

Os sete testes foram executados com sucesso.

### 5. Validação

Foi inicialmente confirmada a integridade da sequência de gerações armazenada no JSON.

**Resultado:** 51 gerações, de G0 a G50.

Foi posteriormente executada a bateria completa de testes:

`python -m unittest discover -s tests -p "test_*.py" -v`

**Resultados obtidos:**

| Componente | Testes aprovados |
|---|---:|
| Character | 9 |
| Battle | 8 |
| Fitness | 11 |
| Genetic Algorithm | 11 |
| Results Exporter | 4 |
| Results Visualizer | 7 |
| **Total** | **50** |

## 14/12/2026 — Análise experimental dos resultados e validação dos gráficos

**Responsável:** André, com assistência do ChatGPT  
**Branch:** `20261214_AAL`  
**Estado:** Análise concluída para uma execução experimental.

### 1. Objetivo

Analisar os resultados produzidos pelo algoritmo genético do GenForge, utilizando os dados armazenados em JSON e os três gráficos gerados pelo módulo `results_visualizer.py`.

A análise pretende avaliar a evolução da fitness, a diversidade genética e as alterações na distribuição dos atributos das personagens.

### 2. Dados da experiência

A experiência utilizou uma população de 30 indivíduos, avaliados ao longo de 51 gerações, numeradas de G00 a G50.

O algoritmo preservou dois indivíduos de elite por geração e utilizou uma mutação máxima de 15 pontos.

O adversário utilizado foi o monstro Gojira, com o genótipo `[75, 60, 40, 25]`.

Não foi definida uma semente aleatória fixa.

### 3. Análise da evolução da fitness

O gráfico `fitness_evolution.png` apresenta a melhor fitness e a fitness média da população ao longo das gerações.

A melhor fitness passou de 0,7114 na geração inicial para 0,7283 na geração final, correspondendo a uma melhoria relativa de aproximadamente 2,38%.

A fitness média apresentou uma evolução mais acentuada, aumentando de 0,2105 para 0,6842.

A melhoria da fitness média ocorreu sobretudo nas primeiras gerações, tendo atingido o valor máximo de aproximadamente 0,7044 na geração G08.

A melhor fitness global foi encontrada pela primeira vez na geração G13. A partir desse momento, não se observaram novas melhorias desse indicador.

A preservação da melhor fitness ao longo das gerações é compatível com o mecanismo de elitismo implementado.

A estagnação observada não permite concluir que tenha sido encontrado o ótimo global.

### 4. Análise da diversidade genética

O gráfico `genetic_diversity.png` apresenta o número de genótipos distintos em cada geração.

A diversidade variou entre 23 e 30 genótipos distintos, com uma média aproximada de 27,06.

Na geração final, foram identificados 27 genótipos diferentes entre os 30 indivíduos da população, correspondendo a 90% de diversidade.

Apesar de a melhor fitness ter estabilizado na geração G13, a diversidade genética manteve-se relativamente elevada.

Este resultado sugere que o processo evolutivo continuou a gerar diferentes combinações de atributos, sem produzir melhorias adicionais da melhor solução.

A diversidade genética deve ser distinguida da diversidade de desempenho, uma vez que genótipos diferentes podem produzir valores de fitness semelhantes.

### 5. Análise da evolução dos atributos

O gráfico `best_attributes.png` representa a distribuição dos atributos do melhor genótipo de cada geração.

A melhor configuração encontrada foi:

| Atributo | Pontos |
|---|---:|
| HP | 50 |
| Ataque | 78 |
| Defesa | 47 |
| Velocidade | 25 |
| Total | 200 |

Esta configuração surgiu pela primeira vez na geração G13 e manteve-se como a melhor solução identificada até G50.

A solução apresenta o valor mínimo permitido de HP, uma maior concentração de pontos no ataque e uma distribuição intermédia entre defesa e velocidade.

Os resultados referem-se especificamente ao adversário Gojira e não demonstram que esta configuração seja a melhor para outros adversários ou condições de combate.

Foi igualmente observado que diferentes nomes de personagens podem estar associados ao mesmo genótipo, devido à geração aleatória de nomes durante a avaliação.

Por este motivo, a análise evolutiva utiliza os atributos genéticos como identificadores da configuração, em vez dos nomes.

### 6. Validação dos dados

O ficheiro `genforge_experiment.json` foi analisado para verificar a coerência dos resultados.

Foram confirmados:

- 51 registos de gerações, numerados sequencialmente de G00 a G50;
- População de 30 indivíduos em todos os registos;
- Genótipos dos melhores indivíduos com exatamente 200 pontos;
- Respeito pelos valores mínimos dos atributos;
- Evolução não decrescente da melhor fitness;
- Existência de sete configurações distintas entre os melhores genótipos registados;
- Preservação do melhor genótipo entre G13 e G50.

Os valores armazenados no JSON são coerentes com as representações gráficas produzidas.

### 7. Limitações identificadas

A análise corresponde a uma única execução do algoritmo genético.

Como não foi utilizada uma semente aleatória fixa, os resultados não são diretamente reprodutíveis a partir dos parâmetros registados.

Também não foram realizados, nesta etapa, estudos estatísticos com múltiplas execuções independentes.

A estagnação da melhor fitness não demonstra, por si só, convergência para uma solução globalmente ótima.

Para uma avaliação mais rigorosa, recomenda-se a realização de experiências repetidas com sementes controladas e a comparação com estratégias de referência, como a procura aleatória.

### 8. Conclusão

Os resultados demonstram que o algoritmo genético conseguiu melhorar a qualidade média da população e preservar as melhores soluções encontradas.

A evolução da melhor fitness estabilizou na geração G13, enquanto a diversidade genética se manteve relativamente elevada até ao final da experiência.

A análise confirma a utilidade da exportação JSON e da visualização gráfica para estudar o comportamento do algoritmo.

Os resultados obtidos constituem evidências experimentais de uma execução, devendo ser complementados com experiências adicionais para permitir conclusões mais generalizáveis.

---

## 14/12/2026 — Validação de tipos de atributos e atualização dos testes

**Contexto:** continuação do trabalho após o merge do PR #2 na `master` e a refatoração para o pacote `genforge/`.  
**Estado:** correção de tipos implementada por um colega e validada localmente; os dois testes adicionais foram executados com sucesso. O estado de commit/PR destes testes deve ser confirmado no Git antes de os considerar integrados.

### 1. Objetivo

Confirmar que os quatro atributos de uma personagem (`HP`, `attack`, `defense`, `speed`) são inteiros Python, positivos e com soma igual a 200, rejeitando entradas decimais e booleanas que poderiam ultrapassar validações exclusivamente aritméticas.

### 2. Implementação e responsabilidades

- **Correção no módulo de produção:** efetuada por um colega em `genforge/character.py`, no commit `c703cfb` (`Add attribute type validation`). A validação utiliza `type(attribute) is int` e lança `TypeError` para tipos inválidos. Não foi necessário voltar a modificar este módulo nesta intervenção.
- **Complemento de testes:** foram acrescentados dois métodos a `tests/test_character.py`, mantendo os nove testes anteriores:
  - `test_float_attributes_are_rejected` — exige `TypeError` para a distribuição `[50.5, 50.5, 49, 50]`, cuja soma é 200, mas que contém números decimais.
  - `test_boolean_attributes_are_rejected` — exige `TypeError` para `[True, 99, 50, 50]`, que soma 200 devido ao comportamento aritmético de `bool` em Python.
- **Integração e validação:** os testes foram integrados e executados localmente pelo estudante, com assistência do ChatGPT na elaboração dos casos de teste e documentação. Os comentários e *docstrings* acrescentados ao código estão em inglês.

### 3. Validação local

Comando para os testes de personagens:

```cmd
python -m unittest discover -s tests -p "test_character.py" -v
```

Resultado observado: **11 testes aprovados**, em **0,003 s**, sem falhas nem erros.

Comando para a bateria completa:

```cmd
python -m unittest discover -s tests -p "test_*.py" -v
```

Resultados confirmados:

| Componente | Testes aprovados |
|---|---:|
| Character | 11 |
| Battle | 8 |
| Fitness | 11 |
| Genetic Algorithm | 11 |
| Results Exporter | 4 |
| Results Visualizer | 7 |
| **Total** | **52** |

**Resultado global:** `Ran 52 tests in 0.612s` — `OK` (**0 falhas; 0 erros**).

Foi também executado `python -m genforge` com sucesso, avaliando **G00 a G50** e exportando um único ficheiro `runs/genforge_experiment.json` no final. Nesta execução específica, a melhor fitness atingiu **1,0000 em G10** com o genótipo `[54, 117, 3, 26]` e manteve-se até G50. Trata-se de uma execução sem semente fixa; estes valores não são resultados estatísticos gerais.

### 4. Conceitos da unidade curricular

Validação de tipos e contratos de dados, hierarquia de tipos do Python (`bool` e `int`), tratamento de exceções (`TypeError`), testes unitários com `unittest`, prevenção de regressões e separação entre implementação e validação.

### 5. Conclusão e próxima ação

A validação de tipos implementada pelo colega está coberta pelos dois novos testes, e a bateria completa passou de **50 para 52 testes aprovados** no ambiente local. Antes de abrir um novo PR, confirmar a branch ativa e incluir apenas os ficheiros efetivamente modificados (`tests/test_character.py`, documentação e eventuais correções específicas no README), sem reintroduzir alterações já integradas na `master`.

