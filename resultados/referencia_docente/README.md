# Experiências com as instâncias da UC

Este conjunto substitui como resultado principal a primeira amostra, que usava labirintos e mapas criados pelo nosso próprio gerador. Agora são usadas todas as **210 grelhas distintas** e as **220 consultas de rotas** do ficheiro fornecido na UC. Mantivemos os **200 puzzles gerados pelo grupo**, porque a folha Puzzle8 anunciada no Excel não está incluída.

O CSV contém **1 890 procuras** (630 casos × BFS, DFS e A*). Os três algoritmos encontraram solução em todos os casos. A soma dos tempos individuais registados é 80,76 s nesta máquina.

| Conjunto | Algoritmo | Nós expandidos, média | Passos, média | Custo, média |
|---|---:|---:|---:|---:|
| Labirinto (210) | BFS | 225,1 | 32,59 | 32,59 |
| Labirinto (210) | DFS | 165,4 | 90,27 | 90,27 |
| Labirinto (210) | A* | 139,9 | 32,59 | 32,59 |
| Puzzle (200) | BFS | 72 875,2 | 21,46 | 21,46 |
| Puzzle (200) | DFS | 95 634,9 | 46 964,04 | 46 964,04 |
| Puzzle (200) | A* | 1 453,6 | 21,46 | 21,46 |
| Rotas (220) | BFS | 20,5 | 4,89 | 329,80 km |
| Rotas (220) | DFS | 14,4 | 9,09 | 602,59 km |
| Rotas (220) | A* | 12,8 | 5,56 | 301,51 km |

## Conferência com os valores ótimos

- Nos labirintos, BFS e A* igualaram o comprimento ótimo indicado pelo Excel em **210/210** casos; DFS igualou-o em **14/210**.
- No puzzle, A* igualou o número mínimo de movimentos encontrado pelo BFS em **200/200** casos; DFS não igualou em nenhum.
- Nas rotas, A* igualou o custo mínimo de Dijkstra em **220/220** consultas. BFS procura o menor número de troços, que é um objetivo diferente do custo ponderado por distância; por isso, o seu número de troços não se compara ao valor ótimo de Dijkstra como se fossem a mesma medida.

## Conteúdo

- `procura.csv`: uma linha por algoritmo e caso. `source` identifica a origem; `reference_steps` e `reference_cost` guardam as referências ótimas existentes.
- `graficos_horizontais/`: médias e amplitudes observadas; a linha vertical tracejada marca a média ótima no gráfico dos comprimentos do labirinto e no custo das rotas.
- `gifs/`: animações dos labirintos oficiais L001 (8×8), L105 (20×20) e L210 (29×29).
- [Ficheiro de instâncias original](../../dados/instancias_tema4_docente.xlsx): fonte do docente.

O Excel descreve o próprio dataset como sintético. As distâncias de estrada são aproximações para exercícios e não distâncias reais de viagem.

Para repetir: `python main.py --problem search --instances 200 --reference-data dados/instancias_tema4_docente.xlsx --output resultados/referencia_docente`.
