"""O 'main' do projeto: roda tudo do zero e mostra quanto tempo cada etapa levou.

1. apaga os quadros gerados antes
2. extrai os quadros de todos os vídeos da pasta (padrão: data/video)
3. roda o detector (GPU) nos quadros
4. rastreia e mostra quantos caminhões passaram

Uso: uv run python scripts/pipeline.py [pasta_dos_videos]
"""

import shutil
import subprocess
import sys
import time
from pathlib import Path

QUADROS = Path("data/quadros")
SCRIPTS = Path(__file__).parent  # a pasta onde este arquivo está
QUADROS_POR_SEGUNDO = 4  # mais quadros = caixas mais próximas entre um quadro e o seguinte


def rodar(script: str, *argumentos: str) -> None:
    """Roda outro script com o mesmo Python, como se fosse no terminal."""
    subprocess.run([sys.executable, str(SCRIPTS / script), *argumentos], check=True)


def main() -> None:
    videos = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/video")
    etapas = [
        ("apagar quadros", lambda: shutil.rmtree(QUADROS, ignore_errors=True)),
        (
            "extrair quadros",
            lambda: rodar(
                "extrair_quadros.py", str(videos), str(QUADROS), str(1 / QUADROS_POR_SEGUNDO)
            ),
        ),
        ("detectar (GPU)", lambda: rodar("detectar.py", str(QUADROS), "cuda")),
        ("rastrear", lambda: rodar("rastrear.py", str(QUADROS), "0.5", str(QUADROS_POR_SEGUNDO))),
    ]

    tempos = []
    inicio_total = time.perf_counter()
    for nome, etapa in etapas:
        print(f"\n=== {nome} ===", flush=True)
        inicio = time.perf_counter()
        etapa()
        tempos.append((nome, time.perf_counter() - inicio))
    total = time.perf_counter() - inicio_total

    print("\n=== tempo ===")
    for nome, segundos in tempos:
        print(f"{nome:<18}{segundos:>7.1f} s")
    print(f"{'TOTAL':<18}{total:>7.1f} s")


if __name__ == "__main__":
    main()
