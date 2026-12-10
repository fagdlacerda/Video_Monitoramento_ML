"""Extrai quadros de um vídeo .dav, ou de todos os .dav de uma pasta.

Uso: uv run python scripts/extrair_quadros.py <video.dav ou pasta> <pasta_saida> [a_cada_segundos]
Ex.: uv run python scripts/extrair_quadros.py data/video data/quadros 1
"""

import re
import sys
import time
from pathlib import Path

from video_monitoramento_ml.extracao import extrair_quadros


def prefixo_da_camera(nome_video: str) -> str:
    """'Draga-Ch.2-CAM 3-2024-09-24-10-22-36.dav' -> 'cam3_' (ou '' se não achar)."""
    m = re.search(r"CAM (\d+)", nome_video)
    return f"cam{m.group(1)}_" if m else ""


def main() -> None:
    entrada, saida = Path(sys.argv[1]), Path(sys.argv[2])
    a_cada = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    videos = sorted(entrada.glob("*.dav")) if entrada.is_dir() else [entrada]

    for video in videos:
        inicio = time.perf_counter()
        salvos = extrair_quadros(video, saida, a_cada, prefixo_da_camera(video.name))
        segundos = time.perf_counter() - inicio
        if salvos:
            print(
                f"{video.name}: {len(salvos)} quadros, de {salvos[0][1]} a {salvos[-1][1]} "
                f"({segundos:.1f} s)"
            )
        else:
            print(f"{video.name}: nenhum quadro")


if __name__ == "__main__":
    main()
