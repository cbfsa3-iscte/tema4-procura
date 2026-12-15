# Começa aqui: o projeto explicado sem jargão

## Em poucas palavras

Este projeto compara maneiras diferentes de encontrar uma solução. Por exemplo: como sair de um labirinto, resolver um puzzle ou escolher um caminho num mapa. Também testámos agentes em 4-em-linha e xadrez, onde cada jogada tem de considerar as respostas do adversário.

A pergunta geral é: **qual destas maneiras encontra uma boa solução usando menos trabalho?** O programa mede esse trabalho contando quantos estados ou jogadas analisa.

## O que significam os nomes

Nos problemas de caminho e puzzle, usamos três estratégias:

- **BFS**: explora primeiro as opções mais próximas do início, camada por camada. Com passos de custo igual, encontra o caminho com menos passos.
- **DFS**: escolhe um caminho e segue-o até onde consegue antes de voltar atrás. Pode encontrar uma solução rapidamente, mas essa solução pode ser longa.
- **A\***: usa o custo já percorrido e uma estimativa do que falta para escolher por onde continuar. A estimativa ajuda-o a orientar a procura.

No 4-em-linha e no xadrez, a comparação é diferente. Aí os bots usam **minimax**, que simula jogadas próprias e respostas do adversário. Os rótulos BFS, DFS e A* indicam ordens diferentes para examinar as jogadas dentro dessa procura. Portanto, no xadrez e no 4-em-linha, não estamos a comparar BFS, DFS e A* clássicos de forma direta.

## O que foi estudado

| Parte | O que o programa faz | O que observamos |
|---|---|---|
| Labirinto, puzzle das 8 peças e rotas | Tenta encontrar um caminho ou chegar a um estado final com BFS, DFS e A* | Se encontrou a solução, quantos passos/custo teve e quantos estados analisou |
| 4-em-linha | Faz partidas entre bots com diferentes ordens de procura | Quem ganhou, quantas jogadas houve e até que profundidade o bot conseguiu analisar |
| Xadrez | Faz torneios entre bots e guarda as partidas completas | Resultados, profundidade, esforço de procura e lances em formato PGN |

Os labirintos e as rotas vêm do conjunto de dados fornecido na UC e incluem respostas ótimas para validação. O puzzle continua a usar instâncias criadas pelo grupo: o Excel recebido anuncia uma folha Puzzle8, mas essa folha está ausente. Em todos os conjuntos, BFS, DFS e A* recebem os mesmos casos.

## Como ler os resultados

- **Nós expandidos**: quantas posições ou situações o algoritmo teve de analisar. Em geral, menos significa menos trabalho de procura.
- **Passos**: comprimento do caminho encontrado.
- **Custo**: valor total das ações. Nas rotas, um caminho com menos ligações pode ter custo maior, porque as ligações têm pesos diferentes.
- **Tempo**: duração observada no computador usado. Pode mudar noutro computador.
- **Vitórias, empates e derrotas**: resultados das partidas dos bots.
- **Profundidade**: quantas jogadas futuras o bot conseguiu analisar por turno. Mais profundidade, por si só, não garante uma vitória.

Os resultados descrevem as instâncias e partidas que jogámos; não provam que um algoritmo será sempre melhor em todos os problemas.

## O que é essencial e o que é extra

O objetivo principal do Tema 4 é implementar procura e comparar o desempenho com métricas e gráficos. A extensão a cinco problemas torna o projeto mais amplo. A parte principal da comparação é labirinto, puzzle, rotas e o torneio de 4-em-linha; o xadrez foi acrescentado como outro jogo adversarial.

Também existem análises extra de xadrez:

- estimativas Elo dos bots, calculadas a partir de torneios pequenos e de uma configuração Stockfish Lite;
- avaliações dos lances com Stockfish/WintrChess;
- comparação dos torneios com 0,1 e 1 segundo por jogada;
- uma partida humana contra A* para mostrar na apresentação.

Estas análises ajudam a explorar os resultados, mas não são necessárias para explicar os conceitos principais. A partida humana está em `resultados/apresentacao/` e não conta como resultado do torneio.

## Onde procurar cada coisa

- `README.md`: comandos e instruções técnicas do projeto.
- `metodologia.md`: descrição mais formal dos experimentos e das limitações.
- `resultados/referencia_docente/README.md`: resumo dos resultados atuais e da validação ótima.
- `resultados/referencia_docente/procura.csv`: resultados atuais nos 210 labirintos, 220 consultas de rotas e 200 puzzles.
- `dados/instancias_tema4_docente.xlsx`: dataset sintético fornecido na UC, com referências ótimas para labirintos e rotas.
- `resultados/referencia_docente/gifs/`: três animações de labirintos fornecidos pelo docente.
- `resultados/4emlinha.csv` e `resultados/xadrez.csv`: uma linha por partida dos torneios principais.
- `resultados/xadrez.pgn`: partidas de xadrez completas, que podem ser abertas num visualizador de xadrez.
- `resultados/graficos/`: gráficos gerados a partir dos CSVs.
- `resultados/apresentacao/`: partida humana contra A* e respetiva análise para a apresentação.
- `documentacao/Relatorio_Tema4_versao_revisada.docx`: versão atual do rascunho do relatório.
- `documentacao/GUIA_WORKSPACE.md`: mapa detalhado das pastas e instruções de execução.

## Se só tens alguns minutos

1. Lê o resumo de `resultados/referencia_docente/README.md` para ver o que aconteceu.
2. Usa este ficheiro para perceber os termos básicos.
3. Abre o relatório revisto para ver como os resultados se ligam à metodologia.
4. Se quiseres confirmar um número, abre o CSV correspondente ou o guia do workspace.

Não precisas de compreender todos os detalhes internos do xadrez para explicar a comparação principal. O essencial é dizer qual era a pergunta, que métodos foram comparados, que medidas recolhemos e o que os resultados permitem concluir — incluindo as limitações.
