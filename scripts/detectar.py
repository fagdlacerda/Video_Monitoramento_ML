"""Roda o detector pré-treinado em todas as imagens de uma pasta e grava deteccoes.csv.

Uso: uv run python scripts/detectar.py data/jpg [cuda|cpu]
"""

import csv
import sys
import time
from pathlib import Path

from PIL import Image

from video_monitoramento_ml.deteccao import carregar_modelo, detectar

COLUNAS = ["img", "classe", "confianca", "x1", "y1", "x2", "y2"]


def main() -> None:
    pasta = Path(sys.argv[1])
    dispositivo = sys.argv[2] if len(sys.argv) > 2 else "cuda"
    modelo, categorias = carregar_modelo(dispositivo)
    imagens = sorted(pasta.glob("*.jpg"))

    inicio = time.perf_counter()
    with open(pasta / "deteccoes.csv", "w", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUNAS)
        escritor.writeheader()
        for caminho in imagens:
            for achado in detectar(modelo, categorias, Image.open(caminho), dispositivo):
                escritor.writerow({"img": caminho.name, **achado})
    segundos = time.perf_counter() - inicio

    por_imagem = segundos / len(imagens)
    print(f"{len(imagens)} imagens em {segundos:.1f} s ({por_imagem:.3f} s por imagem)")
    print(f"Resultado em {pasta / 'deteccoes.csv'}")


if __name__ == "__main__":
    main()
