"""Desenha as caixas do deteccoes.csv por cima dos quadros, para olhar o que o detector viu.

Salva cópias em <pasta>/caixas/ (os originais não mudam).
Caminhão (truck) em vermelho; as outras classes em amarelo. Cada caixa leva "classe confiança".

Uso: uv run python scripts/desenhar_caixas.py data/quadros [limiar]
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main() -> None:
    pasta = Path(sys.argv[1])
    limiar = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    saida = pasta / "caixas"
    saida.mkdir(exist_ok=True)

    deteccoes = defaultdict(list)  # nome do quadro -> linhas do CSV
    with open(pasta / "deteccoes.csv", newline="") as f:
        for d in csv.DictReader(f):
            if float(d["confianca"]) >= limiar:
                deteccoes[d["img"]].append(d)

    fonte = ImageFont.load_default(size=22)
    for caminho in sorted(pasta.glob("*.jpg")):
        imagem = Image.open(caminho).convert("RGB")
        desenho = ImageDraw.Draw(imagem)
        for d in deteccoes[caminho.name]:
            x1, y1, x2, y2 = (int(d[k]) for k in ("x1", "y1", "x2", "y2"))
            cor = "red" if d["classe"] == "truck" else "yellow"
            desenho.rectangle((x1, y1, x2, y2), outline=cor, width=4)
            texto = f"{d['classe']} {float(d['confianca']):.2f}  [{x1}-{x2}]"
            desenho.text((x1 + 6, y1 + 4), texto, fill=cor, font=fonte)
        imagem.save(saida / caminho.name, quality=90)

    print(f"{len(list(saida.glob('*.jpg')))} quadros desenhados em {saida}")


if __name__ == "__main__":
    main()
