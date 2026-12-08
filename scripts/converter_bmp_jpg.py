"""Converte as fotos BMP exportadas do DVR para JPEG com nomes simples: img001.jpg, img002.jpg...

A data e a hora saem do nome, mas ficam guardadas em indice.csv (img, nome_original, data_hora),
porque treino e teste são separados por data.

Uso: uv run python scripts/converter_bmp_jpg.py data/imagem data/jpg
"""

import csv
import re
import sys
from pathlib import Path

from PIL import Image

PADRAO = re.compile(r"(\d{4}-\d{2}-\d{2})-(\d{2})-(\d{2})-(\d{2})")


def main() -> None:
    origem, destino = Path(sys.argv[1]), Path(sys.argv[2])
    destino.mkdir(parents=True, exist_ok=True)
    with open(destino / "indice.csv", "w", newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(["img", "nome_original", "data_hora"])
        for i, bmp in enumerate(sorted(origem.glob("*.bmp")), start=1):
            jpg = f"img{i:03d}.jpg"
            Image.open(bmp).convert("RGB").save(destino / jpg, quality=90)
            data, h, m, s = PADRAO.search(bmp.name).groups()
            escritor.writerow([jpg, bmp.name, f"{data} {h}:{m}:{s}"])
            print(f"{bmp.name} -> {jpg}")


if __name__ == "__main__":
    main()
