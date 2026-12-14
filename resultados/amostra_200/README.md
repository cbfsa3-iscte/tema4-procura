# Amostra de 200 casos de procura

Foram executadas 200 instâncias por problema (labirinto, puzzle das 8 peças e rotas), com BFS, DFS e A* em cada instância: **600 casos de problema e 1 800 procuras**. Todos os algoritmos encontraram solução nos 200 casos de cada problema.

A execução demorou cerca de **79 segundos**. O CSV regista 78,79 segundos somados nos tempos individuais de procura; o tempo total de relógio é aproximadamente esse valor.

As instâncias crescem de dificuldade: labirintos de 8×8 a 207×207; mapas de rotas de 3×4 a 52×53; puzzle baralhado com 8 a 406 movimentos legais. O número de movimentos de baralhamento não é a distância ótima ao objetivo. As sementes tornam os dados reproduzíveis.

- `procura.csv`: resultados detalhados por instância e algoritmo.
- `graficos_horizontais/`: médias e amplitudes mínimo–máximo observadas.
- `gifs/`: visualizações de BFS, DFS e A* a explorar em paralelo os labirintos das instâncias 1, 6 e 12.
- `../EXPANSAO_DAS_AMOSTRAS.md`: resumo comparativo, incluindo o torneio de 4-em-linha.

Para repetir: `python main.py --problem search --instances 200 --output resultados/amostra_200`.
