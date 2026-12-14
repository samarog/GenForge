# GenForge — Registo de alterações e validação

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
