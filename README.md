# Tema 4 — Agentes inteligentes com procura

Projeto da UC Introdução à Inteligência Artificial (ISCTE). Compara procura em três problemas de caminho e estado — labirinto, puzzle das 8 peças e planeamento de rotas — e agentes de jogo para 4-em-linha e xadrez.

## Começar

1. Instala Python 3.10 ou superior.
2. Abre o terminal na pasta `tema4_procura`.
3. Instala as dependências necessárias para o xadrez, os dados Excel e os gráficos:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Vê os comandos disponíveis:

   ```bash
   python main.py --help
   ```

## Executar as experiências principais

Cada comando grava os dados na pasta indicada por `--output`. Os testes de procura usam os mesmos casos para BFS, DFS e A*, permitindo comparar as estratégias em condições iguais.

```bash
# 210 labirintos e 220 rotas do conjunto da UC; 200 puzzles do grupo
python main.py --problem search --instances 200 --reference-data dados/instancias_tema4_docente.xlsx --output resultados/referencia_docente

# 20 partidas para cada par de estratégias no 4-em-linha
python main.py --problem connect4 --games 20 --output resultados/connect4_20

# Xadrez: 10 partidas por par, com 0,1 s por jogada
python main.py --problem chess --games 10 --chess-time-limit 0.1 --output resultados
```

O ficheiro `dados/instancias_tema4_docente.xlsx` contém os dados distribuídos na UC. Inclui 210 labirintos e 220 consultas de rotas com referências ótimas. A folha Puzzle8 é mencionada no próprio Excel, mas não consta do ficheiro recebido; por isso, o puzzle continua a usar as 200 instâncias geradas pelo grupo. Os resultados atualizados ficam em `resultados/referencia_docente/`, com origem e valores de referência guardados por linha no CSV. Para regenerar os gráficos:

```bash
python gerar_graficos_proposta.py --input resultados/referencia_docente --output resultados/referencia_docente/graficos_horizontais
```

Os GIFs de `resultados/referencia_docente/gifs/` mostram três dos labirintos fornecidos. Para criar outro, por exemplo o 105.º:

```bash
python visualizar_labirinto.py --reference-data dados/instancias_tema4_docente.xlsx --instance 105 --output resultados/referencia_docente/gifs/L105.gif
```

As execuções podem demorar mais ou menos conforme o computador; o torneio de xadrez com 1 segundo por jogada demorou cerca de 1 h 43 min no computador usado.

## O que significam BFS, DFS e A*?

- **BFS** explora primeiro os estados mais próximos do início. Com custos iguais, encontra uma solução com o menor número de ações.
- **DFS** segue um caminho até onde consegue e depois recua. Pode encontrar uma solução sem garantir que seja a mais curta ou barata.
- **A*** combina o custo já percorrido, `g(n)`, com uma estimativa até ao objetivo, `h(n)`. Essa estimativa é a heurística.

No xadrez e no 4-em-linha, os nomes BFS, DFS e A* identificam a ordem usada para explorar jogadas. Os três agentes usam minimax com poda alfa-beta e o mesmo avaliador; a procura aprofunda enquanto houver tempo. Portanto, estes torneios comparam formas de ordenar a procura dentro do agente de jogo, e não três algoritmos clássicos de jogo completamente independentes.

## Relatório e visualizações

- [Relatório revisto](documentacao/Relatorio_Tema4_versao_revisada.docx): rascunho atualizado com metodologia, resultados, gráficos e fontes. O enunciado pede 10–15 páginas; esta versão tem 15 páginas. Antes da entrega, o grupo deve preencher os nomes e contribuições, verificar os resultados e rever a declaração de utilização de IA.
- [Relatório-base anterior](documentacao/Relatorio_base_Tema4.docx): versão anterior, mantida para consulta.
- [Guia do workspace](documentacao/GUIA_WORKSPACE.md): explica onde estão o código, os dados e os documentos.
- `resultados/referencia_docente/procura.csv`: 1 890 procuras nos labirintos e rotas oficiais e no puzzle gerado pelo grupo.
- `resultados/referencia_docente/graficos_horizontais/`: gráficos atualizados, com linhas de referência ótima onde se aplicam.
- `resultados/referencia_docente/gifs/`: três animações de labirintos do conjunto do docente.
- `resultados/connect4_20/graficos_horizontais/`: gráficos do torneio ampliado de 4-em-linha.
- `documentacao/figuras/relatorio_revisado/`: imagens usadas no relatório revisto.

## Jogar xadrez contra os agentes

Corre um comando no terminal. A partida fica guardada em PGN para poder ser aberta num visualizador de xadrez.

```bash
python jogar_xadrez.py --bot BFS --side white --pgn resultados/jogos_humanos/contra_BFS.pgn
python jogar_xadrez.py --bot DFS --side white --pgn resultados/jogos_humanos/contra_DFS.pgn
python jogar_xadrez.py --bot "A*" --side white --pgn resultados/jogos_humanos/contra_Astar.pgn
```

Usa `--side black` para jogar de pretas. A pasta `resultados/apresentacao/` contém uma partida de demonstração individual, separada dos torneios comparativos.

## Analisar partidas de xadrez

O script `analisar_xadrez_local.py` analisa os lances dos PGNs localmente com o Stockfish 17 Lite e o classificador WintrChess. A análise usada no relatório abrange 60 partidas e 5 819 lances. O rótulo `Critical` é uma categoria do classificador WintrChess; não é uma reprodução exata das categorias do Chess.com. Para reproduzir a análise, é preciso ter Node.js, instalar `python-chess` e obter o WintrChess na pasta `wintrchess-local`, seguindo as instruções detalhadas no [guia do workspace](documentacao/GUIA_WORKSPACE.md).

## Mapa rápido dos ficheiros

- `main.py`: interface de linha de comandos para executar experiências.
- `search.py`: implementações de BFS, DFS e A*.
- `problems.py`: modelos e geradores dos problemas.
- `reference_data.py`: leitura do Excel de instâncias do docente.
- `connect4.py` e `chess_game.py`: regras e agentes dos jogos.
- `jogar_xadrez.py`: partida interativa contra um agente.
- `plots.py` e `gerar_graficos_proposta.py`: geração de gráficos.
- `resultados/`: CSV, PGN, gráficos e resumos das experiências.

Os geradores usam sementes fixas para tornar os casos reproduzíveis. Os tempos dependem do computador e devem ser comparados com cautela. Os agentes dos jogos usam uma avaliação simplificada e não representam motores de xadrez de nível profissional.
