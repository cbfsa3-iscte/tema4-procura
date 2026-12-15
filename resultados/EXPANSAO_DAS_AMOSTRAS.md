# Expansão das experiências

> **Arquivo da execução anterior.** Esta página resume a amostra que usava labirintos e rotas gerados pelo grupo. Os resultados principais foram substituídos pelas instâncias do ficheiro fornecido na UC. Consulta [os resultados atuais](referencia_docente/README.md) e o respetivo [CSV](referencia_docente/procura.csv). O puzzle gerado pelo grupo foi mantido, pois a folha Puzzle8 anunciada no Excel não veio incluída.

Foram realizadas experiências adicionais sem alterar os ficheiros da experiência inicial nem o torneio principal de xadrez.

## Labirintos, puzzle e rotas

Foram usados **200 casos por problema**. Em cada caso, os mesmos três algoritmos foram executados: **600 casos de problema e 1 800 procuras** no total. Todos os algoritmos encontraram solução nos 200 casos de cada problema. Os primeiros 12 casos correspondem às instâncias iniciais; foram acrescentadas 188 instâncias por problema. A execução demorou cerca de **79 segundos** (78,79 segundos somados nos tempos individuais registados no CSV).

| Problema | Algoritmo | Sucesso | Média de nós expandidos | Média de passos | Média de custo |
|---|---|---:|---:|---:|---:|
| Labirinto | BFS | 200/200 | 11 614,5 | 213,0 | 213,0 |
| Labirinto | DFS | 200/200 | 7 839,5 | 5 523,7 | 5 523,67 |
| Labirinto | A* | 200/200 | 8 276,0 | 213,0 | 213,0 |
| Puzzle das 8 peças | BFS | 200/200 | 72 875,2 | 21,5 | 21,46 |
| Puzzle das 8 peças | DFS | 200/200 | 95 634,9 | 46 964,0 | 46 964,04 |
| Puzzle das 8 peças | A* | 200/200 | 1 453,6 | 21,5 | 21,46 |
| Rotas | BFS | 200/200 | 990,0 | 54,0 | 63,40 |
| Rotas | DFS | 200/200 | 501,2 | 501,2 | 588,95 |
| Rotas | A* | 200/200 | 988,2 | 54,0 | 58,88 |

Os casos aumentam de dificuldade ao longo da série. Os labirintos passam de grelhas 8×8 a 207×207; os mapas de rotas passam de 3×4 a 52×53; e o puzzle é baralhado com 8 a 406 movimentos legais antes da procura. O número de movimentos de baralhamento não é necessariamente a distância ótima até ao objetivo, porque o percurso pode revisitar estados.

## Torneio de 4-em-linha

O torneio ampliado tem **20 partidas por par**, 120 partidas no total; o jogador inicial foi equilibrado, com dez jogos por lado inicial em cada par. A duração registada nos CSVs soma cerca de **360 segundos (6 minutos)**.

Para comparar estratégias, os resultados abaixo excluem os confrontos entre dois bots da mesma estratégia. Cada linha conta as partidas contra as outras duas estratégias: 40 participações por bot.

| Bot | Vitórias–empates–derrotas | Partidas | Pontuação |
|---|---:|---:|---:|
| BFS | 29–0–11 | 40 | 72,5% |
| DFS | 1–0–39 | 40 | 2,5% |
| A* | 30–0–10 | 40 | 75,0% |

A pontuação é `(vitórias + 0,5 × empates) / partidas`. O resultado mostra o que aconteceu nestas partidas e continua dependente da avaliação, ordem de exploração e limite temporal do agente.

## Ficheiros

- `amostra_200/procura.csv`: 1 800 linhas, 200 instâncias × 3 algoritmos × 3 problemas.
- `amostra_200/graficos_horizontais/`: gráficos da amostra ampliada.
- `connect4_20/4emlinha.csv`: 120 resultados do novo torneio.
- `connect4_20/graficos_horizontais/resultados_4emlinha.png`: comparação horizontal W–E–D e percentagem de pontuação, excluindo confrontos iguais.
- `graficos/proposta_horizontal/`: proposta revista; os gráficos comparativos W–E–D excluem partidas entre bots da mesma estratégia.

O torneio de xadrez não foi repetido. Os resultados de xadrez existentes permanecem com 10 jogos por par e os mesmos limites temporais já documentados.
