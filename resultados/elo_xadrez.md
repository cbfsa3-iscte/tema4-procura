# Estimativa Elo — torneio de xadrez

## Elo ancorado no Stockfish Lite

| Estratégia | Elo conjunto estimado | Pontuação vs SF 1320 | Elo direto vs SF 1320 | Jogos vs SF |
|---|---:|---:|---:|---:|
| A* (minimax) | 1120 | 25.0% | 1129 | 12 |
| BFS (minimax) | 1065 | 12.5% | 982 | 12 |
| DFS (minimax) | 1026 | 20.8% | 1088 | 12 |

O **Elo conjunto** ajusta ao mesmo tempo os 30 jogos entre bots e os 36 jogos contra Stockfish, fixando o adversário de referência em UCI_Elo 1320. O **Elo direto** usa apenas a pontuação desse bot nas 12 partidas contra a referência.

## Comparação com os confrontos entre bots

| Confronto | Pontuação observada A | Previsão Elo conjunto A | Jogos |
|---|---:|---:|---:|
| A* vs BFS | 40% | 58% | 10 |
| A* vs DFS | 80% | 63% | 10 |
| BFS vs DFS | 45% | 55% | 10 |

## Elo relativo sem adversário de referência

| Estratégia | Elo relativo |
|---|---:|
| A* (minimax) | 1247 |
| BFS (minimax) | 1212 |
| DFS (minimax) | 1141 |

## Resultados usados

| Confronto | Vitórias A | Empates | Vitórias B | Pontuação A | Elo esperado A | Jogos |
|---|---:|---:|---:|---:|---:|---:|
| A* vs BFS | 1 | 6 | 3 | 40% | 55% | 10 |
| A* vs DFS | 7 | 2 | 1 | 80% | 65% | 10 |
| BFS vs DFS | 4 | 1 | 5 | 45% | 60% | 10 |

## Interpretação

O Elo direto dá a cada bot uma estimativa própria a partir de 12 jogos, mas tem incerteza elevada. O Elo conjunto também usa os resultados entre bots e pode, por isso, deslocar a estimativa individual para melhor satisfazer todos os confrontos.
As pontuações observadas não são perfeitamente transitivas. As diferenças entre o resultado observado e a previsão mostram o ruído dos torneios pequenos.
Stockfish Lite UCI_Elo 1320 é a referência de calibração interna, não o Stockfish completo de uma lista de engines. Estes valores não são ratings oficiais nem comparáveis diretamente com Elo humano/FIDE. Dependem da versão Lite, limite de 0,1 s por jogada, avaliador e máquina usada.
