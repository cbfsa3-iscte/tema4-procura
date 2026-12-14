# Guia do workspace do Tema 4

Este guia explica onde está o código, onde são guardados os dados e resultados e como executar o projeto. Os caminhos abaixo são relativos à pasta `tema4_procura/`.

## Mapa rápido

```text
tema4_procura/
├── main.py, search.py, problems.py       # procura e execução dos experimentos
├── connect4.py, chess_game.py            # ambientes adversariais
├── plots.py, ratings.py                  # gráficos e estimativas Elo
├── calibrar_stockfish.py                 # partidas de calibração do xadrez
├── comparar_tempos.py                    # compara torneios com tempos diferentes
├── visualizar_labirinto.py                # cria GIF comparativo BFS/DFS/A*
├── analisar_xadrez_local.py              # análise de PGNs com Stockfish/WintrChess
├── jogar_xadrez.py                       # jogar no terminal contra um bot
├── metodologia.md                        # desenho experimental e limitações
├── documentacao/
│   ├── Relatorio_base_Tema4.docx         # rascunho editável do relatório
│   ├── GUIA_WORKSPACE.md                 # este guia
│   └── figuras/                          # PNGs dos cinco gráficos inseridos no relatório
├── resultados/
│   ├── procura.csv                       # métricas das instâncias de procura
│   ├── graficos/labirinto_bfs_dfs_astar.gif # animação comparativa da instância 6
│   ├── 4emlinha.csv                      # resultados jogo a jogo
│   ├── xadrez.csv, xadrez.pgn            # torneio base de xadrez (0,1 s)
│   ├── xadrez_1s/                        # torneio com limite de 1 s por jogada
│   ├── apresentacao/                     # partida demonstrativa humano vs A* e análise
│   ├── calibracao_stockfish_1320.*        # calibração externa dos três bots
│   ├── *_analise_local.*                 # avaliações dos lances dos PGNs
│   ├── elo_xadrez.md                     # estimativas Elo exploratórias
│   ├── analise_preliminar.md              # resumo agregado já calculado
│   └── graficos/                          # figuras SVG geradas a partir dos CSVs
└── curiosidade/                           # tabuleiro gráfico opcional, fora do estudo
```

Os scripts de análise e jogos humanos também podem criar ficheiros dentro de `resultados/`, por exemplo `jogos_humanos/`. O PGN `partida_curiosidade.pgn` é uma partida pessoal e não deve ser agregado ao torneio académico.

## Que dados existem e o que significam

| Ficheiro ou pasta | Conteúdo | Uso recomendado |
|---|---|---|
| `resultados/procura.csv` | Uma linha por algoritmo, problema e instância: sucesso, tempo, nós, passos e custo | Comparar BFS, DFS e A* nos labirintos, puzzle e rotas |
| `resultados/4emlinha.csv` | Uma linha por partida, incluindo confronto, resultado e esforço de procura | Tabelas e gráficos do torneio de 4-em-linha |
| `resultados/xadrez.csv` | Resultados e métricas por partida no torneio base | Análise de vitórias/empates/derrotas e profundidade |
| `resultados/xadrez.pgn` | Lances completos do torneio base, com comentários de procura | Rever jogos ou analisar cada lance |
| `resultados/xadrez_1s/xadrez.csv` e `.pgn` | Torneio de xadrez repetido com 1 segundo alvo por jogada | Comparar o efeito de mais tempo; manter separado do torneio base |
| `resultados/calibracao_stockfish_1320.csv` e `.pgn` | 36 partidas, 12 por bot, contra Stockfish Lite configurado em UCI_Elo 1320 | Referência exploratória para ratings, não equivalente ao Stockfish completo |
| `resultados/xadrez_analise_local.csv` | Avaliação/classificação dos lances dos 60 PGNs do torneio base | Análise de qualidade dos lances; profundidade 12, Stockfish 17 Lite |
| `resultados/apresentacao/` | PGN e avaliação da partida humana contra A* | Exemplo para a apresentação oral; excluído das estatísticas comparativas |
| `resultados/graficos/*.svg` | Gráficos fonte criados a partir dos dados tabulares | Versões vetoriais para navegador e regeneração |
| `documentacao/figuras/*.png` | Cópias rasterizadas dos cinco gráficos fonte | Imagens incorporadas no DOCX para compatibilidade com Word |
| `resultados/graficos/labirinto_bfs_dfs_astar.gif` | Animação dos três métodos no mesmo labirinto (instância 6) | Recurso visual para compreender a exploração; cada frame representa uma expansão por método |

Os CSV são os dados tabulares para cálculos; PGN é o formato de partidas de xadrez; Markdown guarda interpretações; SVG guarda figuras vetoriais. As execuções com 0,1 s e 1 s são condições experimentais distintas: não juntar as suas partidas sem identificar a condição.

## Como reproduzir a execução principal

1. Abrir PowerShell ou Terminal na pasta `tema4_procura/`.
2. Instalar as dependências Python: `python -m pip install -r requirements.txt`.
3. Consultar opções: `python main.py --help`.
4. Recriar as instâncias e torneios principais: `python main.py --problem all --instances 12 --games 10 --output resultados`.
5. Recriar os gráficos: `python plots.py --input resultados --output resultados/graficos`.
6. Criar/atualizar o GIF do labirinto: `python visualizar_labirinto.py --instance 6`.

Para repetir só o torneio de xadrez a 1 s, usar `python main.py --problem chess --games 10 --chess-time-limit 1.0 --output resultados/xadrez_1s`. Esta execução demora bastante mais que a de 0,1 s. Uma nova execução nos mesmos caminhos substitui ficheiros de saída com o mesmo nome; guardar variantes numa pasta diferente se for necessário preservar os resultados atuais.

Para estimar Elo com os ficheiros existentes: `python ratings.py --input resultados/xadrez.csv --calibration resultados/calibracao_stockfish_1320.csv --output resultados/elo_xadrez.md`. Para atualizar a comparação de tempos: `python comparar_tempos.py --baseline resultados/xadrez.csv --extra-time resultados/xadrez_1s/xadrez.csv`.

## Como se relacionam as partes

`main.py` liga os modelos de problemas aos algoritmos e exporta CSV/PGN. `search.py` implementa BFS, DFS e A*. `problems.py` gera e representa labirintos, puzzle e mapas de rotas. `visualizar_labirinto.py` regista as posições expandidas e cria um GIF com os métodos lado a lado. `connect4.py` e `chess_game.py` contêm as regras, avaliação e agentes minimax com poda alfa-beta; nos jogos, os nomes BFS/DFS/A* identificam ordens de exploração diferentes sob o mesmo avaliador e limite de tempo, não versões clássicas desses algoritmos. `plots.py`, `ratings.py` e `comparar_tempos.py` processam os resultados existentes. `analisar_xadrez_local.py` lê PGNs e produz avaliações de lance; `jogar_xadrez.py` permite uma partida humana contra um bot.

## Dependências locais e Git

`.deps/` contém uma cópia local de dependências Python; `wintrchess-local/` contém o projeto WintrChess usado para análise local. Ambos são excluídos do Git por `.gitignore`, assim como caches Python. O README descreve como obter e preparar WintrChess. Não é necessário enviar binários/cache de dependências para o repositório, mas o README deve manter instruções suficientes para os recriar.

O repositório Git atual é local. Para trabalho em grupo, o fluxo esperado é: criar um repositório privado ou público no GitHub/GitLab; adicionar o endereço remoto; fazer commits pequenos com mensagens claras; e enviar (`push`) o código, documentação e resultados necessários. Antes de publicar, confirmar que não se incluem ficheiros de terceiros desnecessários, caches, ambientes virtuais ou dados pessoais. O guia não publica nada automaticamente.

## Distinguir resultados académicos dos extras

O núcleo do trabalho é a procura nos cinco problemas e a comparação experimental com métricas adequadas. A análise de ratings Elo, as classificações de lances no xadrez, o torneio com 1 s e a interface gráfica de curiosidade são extensões. Podem enriquecer a discussão, mas devem aparecer como análises exploratórias e não substituir a comparação principal exigida pelo Tema 4.
