# Análise preliminar dos resultados

Execução com 12 instâncias de dificuldade crescente por problema e 10 jogos por confronto em cada torneio, alternando lado inicial ou cor. No 4-em-linha e no xadrez, cada agente recebeu um orçamento alvo de 0,1 s por jogada e aprofundamento iterativo, com profundidade máxima 8. Foram 60 partidas por jogo, 120 no total. O tempo das duas execuções mais recentes foi aproximadamente 12 min 54 s neste computador.

## Procura de caminhos/estados

| Problema | Algoritmo | Sucesso | Média de nós expandidos | Média de passos | Média de custo |
|---|---:|---:|---:|---:|---:|
| Labirinto | BFS | 12/12 | 148,8 | 25,0 | 25,0 |
| Labirinto | DFS | 12/12 | 91,6 | 70,5 | 70,5 |
| Labirinto | A* | 12/12 | 126,2 | 25,0 | 25,0 |
| Puzzle das 8 peças | BFS | 12/12 | 17 742,1 | 15,2 | 15,2 |
| Puzzle das 8 peças | DFS | 12/12 | 99 780,0 | 53 780,7 | 53 780,7 |
| Puzzle das 8 peças | A* | 12/12 | 330,1 | 15,2 | 15,2 |
| Rotas | BFS | 12/12 | 18,7 | 7,0 | 8,27 |
| Rotas | DFS | 12/12 | 10,3 | 10,3 | 12,31 |
| Rotas | A* | 12/12 | 17,9 | 7,0 | 7,77 |

### Leitura dos resultados

- No labirinto, BFS e A* encontraram caminhos ótimos em passos para estas instâncias; DFS expandiu menos nós em média, mas produziu caminhos mais longos.
- No puzzle, A* encontrou caminhos com o mesmo custo médio que BFS e expandiu cerca de 54 vezes menos nós. DFS devolveu caminhos válidos, mas muito longos, porque não procura o caminho mais curto.
- No grafo de rotas, BFS encontrou menos ligações, mas não o menor custo ponderado. A* encontrou em média o menor custo entre as estratégias medidas. DFS foi menos eficiente em custo e passos neste conjunto.
- O número médio de nós não é diretamente comparável entre problemas, pois os espaços de estados e os geradores diferem.

## Torneio de 4-em-linha

Foram jogados dez jogos por par, cinco com cada lado a começar. Não houve empates. BFS venceu os dez jogos contra DFS; A* venceu os dez jogos contra DFS; BFS e A* dividiram os dez jogos, cinco vitórias para cada agente. Nos confrontos entre estratégias iguais, os resultados também ficaram equilibrados entre os dois lados.

Com 0,1 s por jogada, a profundidade média concluída foi cerca de 5,15 para BFS, 4,66 para DFS e 5,39 para A*. A* alcançou maior profundidade média neste conjunto. Estes agentes usam minimax com o mesmo avaliador e diferem na ordem dos sucessores; os resultados são preliminares e não demonstram superioridade geral.

## Torneio de xadrez

O xadrez usa a posição inicial padrão e alterna qual estratégia recebe as brancas, mantendo a regra de as brancas começarem. Com orçamento alvo de 0,1 s por jogada, as profundidades médias foram cerca de 2,06 para BFS, 2,01 para DFS e 2,09 para A*. Houve 17 empates em 60 jogos. BFS venceu 3 dos 10 jogos contra A* (A* venceu 1 e houve 6 empates); BFS venceu 4 dos 10 jogos contra DFS (DFS venceu 5 e houve 1 empate); DFS venceu 1 dos 10 jogos contra A* (A* venceu 7 e houve 2 empates). O baixo horizonte de procura impede conclusões sobre força geral de jogo.

### Efeito de aumentar o orçamento para 1 s por jogada

| Bot | Profundidade média (0,1 s) | Profundidade média (1 s) | W-D-L contra outros bots (0,1 s) | Pontuação (0,1 s) | W-D-L contra outros bots (1 s) | Pontuação (1 s) |
|---|---:|---:|---:|---:|---:|---:|
| BFS | 2,06 | 2,87 | 7-7-6 | 52,5% | 9-5-6 | 57,5% |
| DFS | 2,01 | 2,83 | 6-3-11 | 37,5% | 2-5-13 | 22,5% |
| A* | 2,09 | 3,17 | 8-8-4 | 60,0% | 14-0-6 | 70,0% |

Todos os bots pesquisaram em média mais fundo. A* teve o maior aumento (+1,08 níveis) e também elevou mais a pontuação contra os outros bots (+10 pontos percentuais). BFS melhorou ligeiramente (+5 pp). DFS atingiu maior profundidade, mas pontuou menos (-15 pp) neste conjunto. A* também explorou menos nós por turno e alcançou a maior profundidade média: BFS passou de 547 para 4 999 nós/turno, DFS de 574 para 4 854 e A* de 289 para 2 931. Foram 20 partidas por agente contra estratégias diferentes em cada condição; a amostra é pequena e exploratória. O torneio completo demorou 9 min 44 s a 0,1 s e 1 h 43 min 27 s a 1 s. Ver [comparação detalhada](comparacao_xadrez_0.1s_1s.md).

### Estimativa Elo

| Bot | Elo conjunto estimado |
|---|---:|
| A* (minimax) | 1120 |
| BFS (minimax) | 1065 |
| DFS (minimax) | 1026 |

Estimativa por máxima verosimilhança a partir dos jogos entre bots e de 12 partidas de cada agente contra Stockfish 17 Lite configurado em UCI_Elo 1320. O rating do adversário é fixado em 1320; os valores continuam a ser aproximados, pois essa configuração Lite não é equivalente à versão de Stockfish usada nas listas oficiais. O ranking A* > BFS > DFS é o melhor ajuste conjunto, mas os jogos contra Stockfish colocam DFS acima de BFS por pontuação direta (20,8% vs. 12,5%). As amostras são pequenas e os confrontos originais não são perfeitamente transitivos. Ver [detalhes e comparação](elo_xadrez.md).

## Artefactos

- `procura.csv`: medidas por algoritmo, instância e problema.
- `4emlinha.csv`: resultados de cada jogo.
- `xadrez.csv`: resultados de cada jogo e respetiva terminação.
- `xadrez.pgn`: lances completos das partidas, com comentários de profundidade, nós e tempo por jogada.
- `graficos/nos_expandidos.svg`: comparação do esforço de procura.
- `graficos/custo_caminho.svg`: comparação do custo encontrado.
- `graficos/torneio_4emlinha.svg`: resultados agregados dos agentes.
- `graficos/torneio_xadrez.svg`: resultados agregados dos agentes no xadrez.
- `graficos/profundidade_media.svg`: profundidade média atingida pelos agentes sob o mesmo orçamento temporal.
