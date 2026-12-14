# Tema 4 — Agente inteligente com procura heurística

Projeto académico para comparar procura não informada e informada em cinco problemas: labirintos, puzzle das 8 peças, planeamento de rotas, 4-em-linha e xadrez.

## Novo no projeto?

Começa por [COMECA_AQUI.md](COMECA_AQUI.md), uma explicação em linguagem simples do objetivo, dos algoritmos, dos resultados e das extensões. Depois usa este README para executar o código.

## Estratégias

- **BFS**: explora por camadas. Encontra caminhos com menor número de ações quando todos os passos têm o mesmo custo.
- **DFS**: aprofunda um ramo antes de voltar atrás. A ordem dos sucessores é fixa para tornar as execuções repetíveis.
- **A***: prioriza `g(n) + h(n)`. Nos labirintos usa Manhattan; no puzzle, a soma das distâncias Manhattan; nas rotas, distância em linha reta. Nos jogos, usa minimax com poda alfa-beta e ordenação heurística das jogadas.

Os três algoritmos são comparados nos problemas de caminho/estado único. O 4-em-linha e o xadrez são adversariais: BFS, DFS e A* não são, por si só, políticas de jogo. Para os torneios, cada agente usa minimax com a mesma avaliação e um **limite de tempo igual por jogada**, variando a ordem de exploração. A procura aprofunda iterativamente e conserva a jogada da última profundidade completa; o CSV regista a profundidade média concluída. A poda alfa-beta pode reduzir os nós expandidos conforme a ordem. Nos seis pares, alterna-se o lado inicial no 4-em-linha e a cor branca no xadrez. Esta adaptação não é A* clássico nos jogos.

## Executar

Requer Python 3.10+. O xadrez usa a dependência `python-chess` (instalar com `python -m pip install -r requirements.txt`).

```bash
cd tema4_procura
python main.py --help
python main.py --problem all --instances 12 --games 10 --output resultados
python main.py --problem connect4 --games 10 --output resultados
python main.py --problem chess --games 10 --chess-time-limit 0.1 --output resultados
python jogar_xadrez.py --bot "A*" --side white
python plots.py --input resultados --output resultados/graficos
python ratings.py --input resultados/xadrez.csv --calibration resultados/calibracao_stockfish_1320.csv --output resultados/elo_xadrez.md
python comparar_tempos.py --baseline resultados/xadrez.csv --extra-time resultados/xadrez_1s/xadrez.csv
python visualizar_labirinto.py --instance 6
```

`visualizar_labirinto.py` cria um GIF comparativo de BFS, DFS e A* a explorar o mesmo labirinto. Cada painel avança uma posição expandida por frame; quando um algoritmo termina, o seu resultado fica visível enquanto os outros continuam. O caminho final aparece a amarelo. A instância 6 (13×13, seed 1005) é a predefinida; usa `--instance 1` a `--instance 12` para escolher outra.

![GIF comparativo de BFS, DFS e A* no mesmo labirinto](resultados/graficos/labirinto_bfs_dfs_astar.gif)

## Documentação do projeto

- [Relatório-base editável](documentacao/Relatorio_base_Tema4.docx): rascunho com os resultados atuais, cinco gráficos com legendas/fontes e campos destacados para completar/rever. O enunciado pede 10–15 páginas; confirmar a paginação final no Word depois de preencher as secções e referências.
- [Guia do workspace](documentacao/GUIA_WORKSPACE.md): mapa dos ficheiros, significado dos dados, reprodução das execuções e organização do repositório.

## Jogar contra os bots de xadrez

Corre cada comando separadamente. Cada partida fica guardada num PGN próprio para análise posterior:

```bash
python jogar_xadrez.py --bot BFS --side white --pgn resultados/jogos_humanos/contra_BFS.pgn
python jogar_xadrez.py --bot DFS --side white --pgn resultados/jogos_humanos/contra_DFS.pgn
python jogar_xadrez.py --bot "A*" --side white --pgn resultados/jogos_humanos/contra_Astar.pgn
```

Para jogar de pretas, troca `--side white` por `--side black`.

## Análise local das partidas de xadrez

`analisar_xadrez_local.py` analisa cada lance do PGN com o Stockfish 17 Lite (WASM) incluído no WintrChess e grava avaliações, melhores linhas, classificações e nomes de aberturas. Usa também o classificador original do WintrChess para atribuir Brilliant, Critical, Best, Excellent, Okay, Inaccuracy, Mistake, Blunder, Risky, Forced e Theory. A análise corre localmente; o PGN não é enviado para um serviço externo. Requer Node.js, npm e `python-chess` instalado pelas dependências acima. Para obter o motor e o classificador, clonar o [WintrChess](https://github.com/WintrCat/wintrchess) para `wintrchess-local` dentro desta pasta (esta cópia está excluída do Git do projeto por ser um repositório separado), instalar as dependências e compilar o módulo partilhado:

```bash
git clone --depth 1 https://github.com/WintrCat/wintrchess.git wintrchess-local
npm ci --ignore-scripts --prefix wintrchess-local
npm run build -w shared --prefix wintrchess-local
python analisar_xadrez_local.py --depth 12
```

O comando gera `resultados/xadrez_analise_local.csv` (uma linha por lance) e `resultados/xadrez_analise_local_resumo.md`. O WintrChess chama à categoria relacionada com “Great” **Critical**; “Great” não existe como rótulo próprio no seu classificador. Estes resultados dependem da profundidade e da versão Lite do Stockfish e não equivalem às categorias proprietárias do Chess.com. Aumentar a profundidade pode melhorar a análise, mas demora mais.

O programa gera CSVs com medidas por instância/jogo e um resumo agregado. Também exporta todas as partidas de xadrez em `resultados/xadrez.pgn`, com comentários por jogada sobre agente, profundidade concluída, nós expandidos e tempo usado. O PGN pode ser aberto num visualizador de xadrez ou analisado no relatório. O script de gráficos cria SVGs que podem ser abertos no navegador ou inseridos no relatório. A biblioteca trata a legalidade das jogadas e as regras do xadrez; o motor de procura é implementado pelo grupo. Instâncias geradas usam sementes fixas, para permitir reproduzir os resultados. Os tempos variam com o computador e não devem ser comparados entre máquinas diferentes.

Para a apresentação oral, `resultados/apresentacao/` contém uma partida humana contra A* e a respetiva análise de lances. É uma demonstração individual, separada dos torneios e excluída das estatísticas comparativas.

## Estrutura

- `search.py`: BFS, DFS e A* genéricos e métricas.
- `problems.py`: geradores e modelos dos labirintos, puzzle e rotas.
- `connect4.py` e `chess_game.py`: regras, avaliações e agentes com exploração minimax configurável.
- `jogar_xadrez.py`: permite jogar xadrez no terminal contra BFS, DFS ou A*.
- O módulo `chess_game.py` usa `python-chess` para gerar e validar jogadas legais e tratar regras como xeque-mate, promoção e empate.
- `main.py`: linha de comandos e exportação dos resultados.
- `plots.py`: gráficos comparativos a partir dos CSVs.
- `analisar_xadrez_local.py`: análise local, lance a lance, das partidas de xadrez.
- `wintrchess_classify.mjs`: executa o classificador original do WintrChess sobre as avaliações locais.
- `ratings.py`: estima ratings Elo a partir dos resultados do torneio e da calibração Stockfish.
- `calibrar_stockfish.py`: disputa partidas de calibração contra o Stockfish 17 Lite com força limitada.
- `comparar_tempos.py`: compara resultados de torneios de xadrez com orçamentos temporais diferentes.
- `visualizar_labirinto.py`: gera o GIF comparativo de exploração dos três algoritmos.
- `metodologia.md`: formalização, variáveis experimentais e orientação para análise no relatório.
- `resultados/xadrez.pgn`: partidas completas anotadas.
- `resultados/elo_xadrez.md`: estimativa Elo relativa dos três agentes de xadrez.
- `resultados/xadrez_1s/`: resultados e PGNs do torneio com limite de 1 s por jogada.
- `resultados/comparacao_xadrez_0.1s_1s.md`: comparação entre os orçamentos de 0,1 s e 1 s.

## Protocolo experimental

Para cada problema de caminho, executar BFS, DFS e A* nas mesmas 12 instâncias de dificuldade crescente e registar nós expandidos, tempo, custo do caminho e sucesso. O puzzle usa embaralhamentos sempre solucionáveis; as grelhas e os grafos aumentam gradualmente de tamanho. Nas rotas, BFS/DFS minimizam o número de arestas, enquanto A* minimiza custo ponderado; comparar custo e comprimento em separado. No 4-em-linha e no xadrez, disputar os seis pares com o mesmo limite de tempo por jogada, alternando o lado inicial e a cor branca. Registar vitórias, derrotas, empates, nós expandidos, profundidade média concluída e tempo total. O limite é verificado durante a procura; o tempo real pode excedê-lo ligeiramente pelo custo de terminar a operação em curso.

Os valores de profundidade, tamanho e orçamento devem ser indicados no relatório. A avaliação é experimental: resultados em instâncias sintéticas não provam desempenho em todos os problemas reais.

## Relação com a UC

- **CP3**: representação de estados, procura não informada e informada, heurísticas.
- **OA1/OA3**: formalização de problemas de IA e aplicação/comparação de estratégias de procura.

## Limitações e extensões

Os geradores são sintéticos. A heurística de Manhattan é admissível para grelhas sem diagonais e para o puzzle clássico. DFS não garante solução ótima. Os agentes dos jogos usam limite de profundidade e avaliação aproximada; podem falhar táticas além do horizonte. Não usar os resultados como avaliação de força de jogo profissional.
