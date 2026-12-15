"""Gera gráficos horizontais alternativos para rever antes de os usar no relatório."""
from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "resultados" / "graficos" / "proposta_horizontal"
COLORS = {"BFS": (53, 105, 168), "DFS": (224, 139, 54), "A*": (74, 155, 112)}
OUTCOME_COLORS = {"Vitórias": (74, 155, 112), "Empates": (139, 139, 139),
                  "Derrotas": (200, 91, 86)}
INK = (35, 40, 48)
MUTED = (100, 107, 116)
GRID = (220, 224, 229)
BG = (255, 255, 255)


def font(size: int, bold: bool = False):
    options = (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else
               ["arial.ttf", "DejaVuSans.ttf"])
    for path in options:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def fmt(value: float) -> str:
    if abs(value) >= 10000:
        return f"{value:,.0f}".replace(",", " ")
    if abs(value) >= 1000:
        return f"{value:,.0f}".replace(",", " ")
    if abs(value - round(value)) < 0.05:
        return f"{value:.0f}"
    return f"{value:.1f}".replace(".", ",")


def draw_axis(draw, left, right, y_top, y_bottom, maximum, unit, tick_count=5):
    tick_font = font(17)
    for i in range(tick_count + 1):
        value = maximum * i / tick_count
        x = left + (right-left) * i / tick_count
        draw.line((x, y_top, x, y_bottom), fill=GRID, width=2)
        label = fmt(value)
        box = draw.textbbox((0, 0), label, font=tick_font)
        draw.text((x-(box[2]-box[0])/2, y_bottom+12), label, fill=MUTED, font=tick_font)
    draw.text(((left+right)/2, y_bottom+46), unit, fill=INK, font=font(18), anchor="mt")


def make_mean_range_chart(title: str, stats: dict[str, tuple[float,float,float]],
                          unit: str, note: str, path: Path,
                          reference_value: float | None = None) -> None:
    width, height = 1450, 760
    image = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(image)
    d.text((width/2, 34), title, fill=INK, font=font(31, True), anchor="mt")
    d.text((width/2, 86), "Média por algoritmo; a linha fina mostra o mínimo e o máximo observado",
           fill=MUTED, font=font(18), anchor="mt")
    left, right = 280, 1320
    y_top, y_bottom = 165, 625
    row_count = 3
    row_gap = (y_bottom-y_top) / row_count
    values = [stats[a][0] for a in ("BFS", "DFS", "A*")]
    max_value = max(values, default=1)
    # 12 instances increase in difficulty, so each thin whisker is the observed range.
    max_range = max((high for _, _, high in stats.values()), default=max_value)
    axis_max = max(max_range, reference_value or 0) * 1.12 if max_range else 1
    draw_axis(d, left, right, y_top-8, y_bottom, axis_max, unit)
    if reference_value is not None:
        x_ref = left + (right-left)*reference_value/axis_max
        for y in range(y_top-8, y_bottom, 15):
            d.line((x_ref, y, x_ref, min(y+8, y_bottom)), fill=(95, 101, 109), width=3)
        d.text((x_ref, y_top-27), "ótimo médio", fill=(75, 80, 87),
               font=font(15, True), anchor="ms")
    label_font, value_font = font(20), font(17, True)
    for a_idx, algorithm in enumerate(("BFS", "DFS", "A*")):
        y = y_top + row_gap*(a_idx+0.5)
        value, low, high = stats[algorithm]
        x_mean = left + (right-left)*value/axis_max
        x_low = left + (right-left)*low/axis_max
        x_high = left + (right-left)*high/axis_max
        d.text((left-20, y), algorithm, fill=INK, font=label_font, anchor="rm")
        bar_h = min(42, row_gap*0.55)
        d.rounded_rectangle((left, y-bar_h/2, max(left+1, x_mean), y+bar_h/2),
                            radius=6, fill=COLORS[algorithm])
        d.line((x_low, y, x_high, y), fill=INK, width=3)
        d.line((x_low, y-9, x_low, y+9), fill=INK, width=3)
        d.line((x_high, y-9, x_high, y+9), fill=INK, width=3)
        text = fmt(value)
        tx = min(x_mean+10, right-58)
        d.text((tx, y-bar_h/2-8), text, fill=INK, font=value_font, anchor="lb")
    d.text((24, 700), note, fill=MUTED, font=font(15), anchor="lm")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, dpi=(180,180), optimize=True)


def make_single_search_chart(rows, problem, metric, title, unit, filename):
    algs=("BFS","DFS","A*")
    n_instances=len({r['instance'] for r in rows if r['problem']==problem})
    stats={}
    for alg in algs:
        vals=[float(r[metric]) for r in rows if r['problem']==problem and r['algorithm']==alg and r[metric]]
        stats[(problem,alg)]=(mean(vals), min(vals), max(vals))
    stats_by_algorithm={a:stats[(problem,a)] for a in algs}
    reference_col = ("reference_cost" if problem == "rotas" and metric == "path_cost" else
                     "reference_steps" if problem == "labirinto" and metric == "path_steps" else None)
    refs = [float(r[reference_col]) for r in rows
            if reference_col and r["problem"] == problem and r.get(reference_col)]
    reference_value = mean(refs) if refs else None
    note = f"N={n_instances} instâncias; linha fina = amplitude observada (mín.–máx.)."
    if reference_value is not None:
        note += " Linha tracejada = média ótima de referência."
    make_mean_range_chart(title,stats_by_algorithm,unit,note,OUT/filename,
                          reference_value=reference_value)


def make_stacked_wdl(rows, title, filename):
    strategies=("BFS","DFS","A*")
    totals={s:{k:0 for k in OUTCOME_COLORS} for s in strategies}
    for row in rows:
        a,b,result=row['strategy_1'],row['strategy_2'],row['result']
        # Self-play contributes one win and one loss to the same strategy label;
        # exclude it when the question is comparative strength against other bots.
        if a == b:
            continue
        if result=='draw':
            totals[a]['Empates']+=1; totals[b]['Empates']+=1
        elif result=='player_1':
            totals[a]['Vitórias']+=1; totals[b]['Derrotas']+=1
        else:
            totals[a]['Derrotas']+=1; totals[b]['Vitórias']+=1
    width,height=1450,650
    im=Image.new('RGB',(width,height),BG); d=ImageDraw.Draw(im)
    d.text((width/2,34),title,fill=INK,font=font(31,True),anchor='mt')
    d.text((width/2,86),'Só confrontos entre estratégias diferentes; pontuação = V + 0,5 × E',fill=MUTED,font=font(18),anchor='mt')
    left,right=280,1160; y_top,y_bottom=165,500
    maximum=max(sum(totals[s].values()) for s in strategies)
    draw_axis(d,left,right,y_top,y_bottom,maximum,'Resultados',tick_count=4)
    row_gap=(y_bottom-y_top)/3
    for idx,s in enumerate(strategies):
        y=y_top+row_gap*(idx+0.5); x=left
        d.text((left-20,y),s,fill=INK,font=font(21),anchor='rm')
        for label,color in OUTCOME_COLORS.items():
            val=totals[s][label]
            seg=(right-left)*val/maximum
            if seg:
                d.rectangle((x,y-32,x+seg,y+32),fill=color)
                if seg>38:
                    d.text((x+seg/2,y),str(val),fill='white',font=font(18,True),anchor='mm')
                x+=seg
        n=sum(totals[s].values())
        score=(totals[s]['Vitórias']+0.5*totals[s]['Empates'])/n*100 if n else 0
        d.text((right+18,y),f"{score:.1f}".replace(".", ",") + f"%  (n={n})",fill=INK,font=font(18,True),anchor='lm')
    x=left
    for label,color in OUTCOME_COLORS.items():
        d.rounded_rectangle((x,565,x+20,585),radius=3,fill=color)
        d.text((x+30,575),label,fill=INK,font=font(17),anchor='lm'); x+=190
    d.text((24,625),'Confrontos entre bots da mesma estratégia foram excluídos da comparação.',fill=MUTED,font=font(15),anchor='lm')
    (OUT/filename).parent.mkdir(parents=True,exist_ok=True)
    im.save(OUT/filename,dpi=(180,180),optimize=True)


def make_depth_chart(game_rows, filename):
    colors=COLORS
    labels=[]; values=[]; row_colors=[]
    for game_name,rows in game_rows:
        for strategy in ('BFS','DFS','A*'):
            weighted=turns=0
            for row in rows:
                for player in (1,2):
                    if row[f'strategy_{player}']==strategy:
                        n=int(row[f'turns_player_{player}'])
                        weighted+=float(row[f'mean_depth_player_{player}'])*n
                        turns+=n
            labels.append(f'{game_name} · {strategy}')
            values.append(weighted/turns if turns else 0)
            row_colors.append(colors[strategy])
    width,height=1450,760
    im=Image.new('RGB',(width,height),BG); d=ImageDraw.Draw(im)
    d.text((width/2,34),'Profundidade média concluída nos jogos',fill=INK,font=font(31,True),anchor='mt')
    d.text((width/2,86),'Média ponderada pelo número de turnos',fill=MUTED,font=font(18),anchor='mt')
    left,right=360,1320; y_top,y_bottom=155,650
    maximum=max(values)*1.15
    draw_axis(d,left,right,y_top,y_bottom,maximum,'Plies pesquisados',tick_count=5)
    gap=(y_bottom-y_top)/len(labels)
    for i,(label,value,color) in enumerate(zip(labels,values,row_colors)):
        y=y_top+gap*(i+0.5); x=left+(right-left)*value/maximum
        d.text((left-18,y),label,fill=INK,font=font(19),anchor='rm')
        d.rounded_rectangle((left,y-19,max(left+1,x),y+19),radius=5,fill=color)
        d.text((x+12,y),f'{value:.2f}'.replace('.', ','),fill=INK,font=font(17,True),anchor='lm')
        if i==2:
            d.line((20,y_top+gap*3,width-24,y_top+gap*3),fill=(238,240,243),width=2)
    im.save(OUT/filename,dpi=(180,180),optimize=True)


def make_contact_sheet(paths, filename):
    thumbs=[]
    thumb_w,thumb_h=720,380
    for path in paths:
        im=Image.open(path).convert('RGB')
        im.thumbnail((thumb_w,thumb_h),Image.Resampling.LANCZOS)
        tile=Image.new('RGB',(thumb_w,thumb_h+42),BG)
        tile.paste(im,((thumb_w-im.width)//2,(thumb_h-im.height)//2))
        d=ImageDraw.Draw(tile)
        d.text((thumb_w/2,thumb_h+20),path.stem.replace('_',' '),fill=INK,font=font(17,True),anchor='mm')
        thumbs.append(tile)
    cols=2; rows=math.ceil(len(thumbs)/cols); gap=22
    sheet=Image.new('RGB',(cols*thumb_w+(cols+1)*gap,rows*(thumb_h+42)+(rows+1)*gap),(241,243,246))
    for i,tile in enumerate(thumbs):
        x=gap+(i%cols)*(thumb_w+gap); y=gap+(i//cols)*(thumb_h+42+gap)
        sheet.paste(tile,(x,y))
    sheet.save(OUT/filename,optimize=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=ROOT/'resultados')
    parser.add_argument('--output',type=Path,default=ROOT/'resultados'/'graficos'/'proposta_horizontal')
    args=parser.parse_args()
    global OUT
    OUT=args.output
    OUT.mkdir(parents=True,exist_ok=True)
    rows=read_csv(args.input/'procura.csv') if (args.input/'procura.csv').exists() else []
    algorithms=('BFS','DFS','A*')
    generated=[]
    # Same horizontal layout as the reference image, separated by problem to keep scales readable.
    for problem,label in ([('labirinto','Labirinto'),('puzzle8','Puzzle das 8 peças'),('rotas','Rotas')]
                          if rows else []):
        for metric,metric_label,unit,prefix in [
            ('expanded','Nós expandidos','Nós expandidos','nos'),
            ('path_steps','Passos no caminho','Passos','passos'),
        ]:
            filename=f'{prefix}_{problem}.png'
            make_single_search_chart(rows,problem,metric,
                f'{metric_label} · {label}',unit,filename)
            generated.append(OUT/filename)
    # In route planning, number of edges and weighted cost are separate outcomes.
    if rows:
        filename='custo_rotas.png'
        make_single_search_chart(rows,'rotas','path_cost','Custo total · Rotas','Custo acumulado',filename)
        generated.append(OUT/filename)
    for src,name,filename in [('4emlinha.csv','Resultados · 4-em-linha','resultados_4emlinha.png'),
                              ('xadrez.csv','Resultados · Xadrez (0,1 s)','resultados_xadrez_01s.png')]:
        if (args.input/src).exists():
            make_stacked_wdl(read_csv(args.input/src),name,filename)
            generated.append(OUT/filename)
    if (args.input/'4emlinha.csv').exists() or (args.input/'xadrez.csv').exists():
        depth_file='profundidade_jogos.png'
        games=[]
        for game_name,src in [('4-em-linha','4emlinha.csv'),('Xadrez','xadrez.csv')]:
            if (args.input/src).exists(): games.append((game_name,read_csv(args.input/src)))
        make_depth_chart(games,depth_file)
        generated.append(OUT/depth_file)
    if not generated:
        parser.error('não foram encontrados CSVs reconhecidos na pasta de entrada')
    make_contact_sheet(generated,'visao_geral.png')
    print(f'{len(generated)} charts plus overview saved in {OUT}')
    for path in generated:
        print(path.name)


if __name__=='__main__':
    main()
