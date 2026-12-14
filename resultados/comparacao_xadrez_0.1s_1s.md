# Comparação do torneio de xadrez: 0,1 s vs 1 s por jogada

- Partidas por condição: 60 e 60
- Tempo total medido: 9.7 min a 0,1 s; 103.4 min a 1 s (10.6×).
- Todos os pares e alternâncias de cor foram repetidos; profundidade máxima 8.

## Profundidade e resultados contra estratégias diferentes

| Bot | Profundidade (0,1 s) | Profundidade (1 s) | Variação | Nós/turno (0,1 s) | Nós/turno (1 s) | W-D-L (0,1 s) | Pontuação (0,1 s) | W-D-L (1 s) | Pontuação (1 s) | Variação da pontuação |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BFS | 2.06 | 2.87 | +0.81 | 547 | 4999 | 7-7-6 | 52.5% | 9-5-6 | 57.5% | +5.0 pp |
| DFS | 2.01 | 2.83 | +0.82 | 574 | 4854 | 6-3-11 | 37.5% | 2-5-13 | 22.5% | -15.0 pp |
| A* | 2.09 | 3.17 | +1.08 | 289 | 2931 | 8-8-4 | 60.0% | 14-0-6 | 70.0% | +10.0 pp |

## Confrontos diretos (vitórias da estratégia 1 – empates – vitórias da estratégia 2)

| Par | 0,1 s | 1 s |
|---|---:|---:|
| BFS vs DFS | 4-1-5 | 3-5-2 |
| BFS vs A* | 3-6-1 | 6-0-4 |
| DFS vs A* | 1-2-7 | 0-0-10 |

## Leitura

A* teve o maior aumento médio de profundidade e melhorou a pontuação contra os outros dois agentes. BFS também aumentou a profundidade e melhorou ligeiramente. DFS pesquisou mais fundo, mas a sua pontuação contra os outros caiu neste conjunto.
Cada agente disputou 20 jogos contra estratégias diferentes em cada condição; são amostras pequenas. Os resultados mostram o que aconteceu nestas partidas e não demonstram que a ordem de exploração produzirá o mesmo efeito noutros jogos, limites de tempo ou posições iniciais.
A coluna de pontuação atribui 1 ponto à vitória e 0,5 ao empate, contando apenas partidas entre estratégias diferentes. A profundidade média usa todos os jogos e pondera cada média pelo número de turnos do agente.
