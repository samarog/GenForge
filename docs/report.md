# GenForge — Simulação de combate e otimização com um algoritmo genético

ESGTS   |   Mestrado de Informática Aplicada   |   Programação Avançada

**Elementos do grupo**  
Gonçalo Amaro     /     André Lourenço     /     Rodrigo Branco

## Enunciado

Como distribuir 200 pontos entre vida, ataque, defesa e velocidade para derrotar Gojira no menor número de turnos possível? O grupo desenvolveu em Python um simulador de combate por turnos e um algoritmo genético para procurar essa distribuição. Em caso de vitória no mesmo número de turnos, o algoritmo favorece o herói que conserva a maior proporção da sua vida inicial.

## Implementação

O projeto aplica os princípios da programação orientada a objetos. As classes Hero e Monster herdam da classe abstrata Character a validação dos atributos e o cálculo do dano. A classe Battle gere os turnos e a classe Fitness avalia o desempenho. Para os mesmos atributos iniciais, o resultado do combate é sempre o mesmo.

A população inicial contém 30 heróis. Em cada geração, os dois melhores passam diretamente à seguinte. Para criar cada um dos 28 descendentes, o algoritmo sorteia três candidatos e copia o melhor. A mutação transfere até 15 pontos entre dois atributos, respeitando os valores mínimos e mantendo o total de 200 pontos.

## Resultados

O grupo avaliou três perfis de Gojira em experiências independentes, com 100 execuções por perfil. Cada execução incluiu a população inicial (G00) e 50 gerações de evolução (até G50). A tabela apresenta a percentagem média de heróis que venceram em cada uma das duas populações.

| Perfil de Gojira | Vida / Ataque / Defesa / Velocidade | G00 | G50 |
| --- | --- | ---: | ---: |
| Clássico | 75 / 60 / 40 / 25 | 9,97% | 92,63% |
| Tanque | 100 / 30 / 55 / 15 | 38,23% | 99,93% |
| Assassino | 50 / 70 / 15 / 65 | 23,23% | 96,60% |

## Conclusão

A taxa de vitória final ultrapassou 92% nos três cenários. O maior aumento ocorreu contra o perfil clássico, com uma subida de 9,97% para 92,63%. Neste confronto, atingir 25 pontos de velocidade permite ao herói atacar primeiro, porque o desempate favorece o herói. Aumentar a velocidade só volta a dar vantagem aos 50 pontos, quando passa a atacar duas vezes por turno.

Estes intervalos ajudam a explicar por que motivo a evolução pode estagnar. Com o mesmo número de combates, a pesquisa aleatória obteve uma pontuação média do melhor herói superior nos perfis clássico e assassino. O algoritmo genético obteve o melhor resultado no perfil tanque. Os ensaios mostram que uma população pode aprender a vencer com regularidade sem encontrar a melhor distribuição possível.

Detalhes dos ensaios e código de reprodução em [benchmark.md](benchmark.md).
