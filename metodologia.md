# Metodologia experimental

## Questão de investigação

Como variam a eficiência e a qualidade das soluções de BFS, DFS e A* em problemas de procura com diferentes estruturas? No 4-em-linha, como variam os resultados e o esforço de procura de agentes com políticas distintas de exploração, mantendo constante o avaliador minimax?

## Formalização dos problemas

| Problema | Estado inicial e ações | Objetivo | Heurística A* |
|---|---|---|---|
| Labirinto | Coordenada da célula; mover para uma célula ortogonal livre; custo 1 | Chegar à saída | Distância Manhattan à saída |
| Puzzle das 8 peças | Tuplo 3×3; trocar o espaço vazio com uma peça adjacente; custo 1 | Estado ordenado `(1,2,3,4,5,6,7,8,0)` | Soma das distâncias Manhattan das peças às posições finais |
| Rotas | Cidade num grafo ponderado; percorrer uma ligação | Chegar à cidade destino | Distância euclidiana em coordenadas |
| 4-em-linha | Tabuleiro 6×7 e jogador a jogar; colocar uma peça numa coluna válida | Formar quatro peças consecutivas | Avaliação posicional do tabuleiro, usada na ordenação da procura minimax |
| Xadrez | Posição legal e cor a jogar; executar uma jogada legal | Xeque-mate; também se reconhecem os empates pelas regras da biblioteca | Avaliação material e controlo central, usada na ordenação da procura minimax |

Nos três primeiros problemas, BFS, DFS e A* são algoritmos de procura de caminhos/estados. No grafo de rotas as arestas têm pesos; por isso, BFS e DFS não otimizam o custo ponderado. Reportar tanto o número de arestas como o custo total, e não interpretar BFS como ótimo em custo neste caso.

No 4-em-linha e no xadrez, os três nomes identificam agentes **minimax com diferentes ordens de expansão**, não implementações clássicas independentes de BFS, DFS e A*. Todos partilham a profundidade limite e o avaliador dentro de cada jogo. O valor dos confrontos está em observar o efeito da ordem de sucessores na poda alfa-beta e no número de nós. Como o minimax minimiza/maximiza o mesmo avaliador, pode haver resultados de jogo iguais apesar de diferenças no esforço computacional.

## Instâncias e reprodutibilidade

O comando predefinido cria 12 instâncias crescentes de cada problema de procura, com sementes fixas. Os labirintos aumentam de 8×8 a 19×19 e mantêm um caminho garantido; o puzzle começa com 8 movimentos de mistura e acrescenta 2 por instância, partindo sempre do objetivo, pelo que todas as configurações são solucionáveis; os mapas passam de 3×4 a 5×6 cidades ligadas por arestas com pesos positivos. Os dados são sintéticos e criados pelo próprio código.

Os torneios incluem os seis pares definidos pelo grupo: BFS×BFS, BFS×DFS, BFS×A*, DFS×DFS, DFS×A* e A*×A*. Cada jogada recebe o mesmo orçamento de tempo e o agente usa aprofundamento iterativo, guardando a melhor jogada da última profundidade concluída antes do prazo. A profundidade máxima é configurável, assim como o orçamento em segundos. No 4-em-linha, alterna-se o jogador que começa; no xadrez, alternam-se as cores, pois as brancas movem sempre primeiro. Usar um número par de jogos por confronto permite equilibrar as posições iniciais. Registar profundidade concluída média, nós expandidos e tempo real. O xadrez exporta PGN com comentários por lance para permitir rever as partidas e relacionar as decisões com as métricas de procura.

## Variáveis e métricas

Para labirinto, puzzle e rotas, os CSVs registam sucesso, nós expandidos, sucessores gerados, passos, custo acumulado e tempo. Apresentar médias por problema e algoritmo, e considerar também a dispersão se forem criados gráficos adicionais. O tempo depende do computador; nós expandidos são uma medida mais reproduzível do esforço de procura.

Para o torneio, registar estratégia de cada jogador, quem começou, vencedor, número de jogadas, nós expandidos e tempo. Agregar vitórias, derrotas e empates por agente, verificando o equilíbrio de quem começa. Em confrontos do mesmo agente, atribuir o resultado ao lado que efetivamente ganhou.

## Limitações para discutir

- As instâncias são sintéticas e não representam, por si só, labirintos, redes de transporte ou jogos reais.
- DFS depende da ordem dos sucessores e não garante o caminho mais curto.
- BFS é ótimo em número de passos apenas quando todas as ações têm o mesmo custo.
- A* depende da qualidade e das propriedades da heurística; no grafo gerado, a distância euclidiana é um limite inferior porque cada ligação custa pelo menos a distância entre coordenadas.
- A procura no jogo é limitada em profundidade e usa avaliação aproximada; ameaças para além do horizonte podem não ser detetadas.
- No xadrez, o mesmo orçamento de tempo só permite uma profundidade pequena devido ao grande fator de ramificação; material e controlo central não representam toda a qualidade posicional.
- O limite de tempo é verificado periodicamente durante a procura; o tempo observado pode exceder ligeiramente o orçamento pela duração da operação em curso.
- As conclusões devem distinguir optimalidade do caminho, custo, esforço computacional e qualidade de jogo.

## Ligação curricular

O projeto articula principalmente **CP3**, através da representação do espaço de estados e da comparação de estratégias de procura, e **OA1/OA3**, através da formalização dos problemas e da aplicação de algoritmos de IA.
