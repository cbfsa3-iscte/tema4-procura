# Torneio ampliado de 4-em-linha

20 partidas por par de estratégias, 120 partidas no total. O primeiro jogador foi alternado em cada par, com dez jogos por lado inicial. A duração somada reportada nos CSVs é aproximadamente 360 segundos.

- `4emlinha.csv`: métricas por partida.
- `graficos_horizontais/resultados_4emlinha.png`: W–E–D e percentagem de pontuação nos confrontos entre estratégias diferentes. Os jogos de uma estratégia contra si própria não entram nesta comparação.
- `../EXPANSAO_DAS_AMOSTRAS.md`: resumo agregado.

Para repetir: `python main.py --problem connect4 --games 20 --output resultados/connect4_20`.
