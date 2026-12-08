"""Compara as detecções com o gabarito: o detector acha os caminhões? descarta o resto?

Uso: uv run python scripts/avaliar.py data/jpg
"""

import csv
import sys
from pathlib import Path


def ler_csv(arquivo: Path) -> list[dict]:
    with open(arquivo, newline="") as f:
        return list(csv.DictReader(f))


def avaliar(gabarito: dict[str, bool], palpite: dict[str, bool]) -> tuple[int, int, int, int]:
    """Conta acertos e erros. gabarito e palpite: {img: tem caminhão?}"""
    achou = perdeu = alarme_falso = descartou = 0
    for img, tem in gabarito.items():
        disse = palpite[img]
        if tem and disse:
            achou += 1  # caminhão, e o detector viu
        elif tem:
            perdeu += 1  # caminhão, e o detector NÃO viu (o pior erro)
        elif disse:
            alarme_falso += 1  # não é caminhão, mas o detector disse que é
        else:
            descartou += 1  # não é caminhão, e o detector descartou
    return achou, perdeu, alarme_falso, descartou


def main() -> None:
    pasta = Path(sys.argv[1])
    rotulos = ler_csv(pasta / "rotulos.csv")
    deteccoes = ler_csv(pasta / "deteccoes.csv")
    gabarito = {r["img"]: r["rotulo"] == "caminhao" for r in rotulos}

    n_cam = sum(gabarito.values())
    n_outros = len(gabarito) - n_cam
    print(f"Gabarito: {n_cam} imagens com caminhão, {n_outros} sem\n")
    print(f"{'regra':<32}{'achou':>12}{'descartou':>14}")

    def linha(nome: str, palpite: dict[str, bool]) -> None:
        achou, _, _, descartou = avaliar(gabarito, palpite)
        print(
            f"{nome:<32}{achou:>5}/{n_cam} ({achou / n_cam:4.0%}){descartou:>6}/{n_outros} "
            f"({descartou / n_outros:4.0%})"
        )

    linha("baseline: sempre 'caminhão'", {img: True for img in gabarito})
    for limiar in [0.3, 0.5, 0.7, 0.9]:
        com_truck = {
            d["img"]
            for d in deteccoes
            if d["classe"] == "truck" and float(d["confianca"]) >= limiar
        }
        linha(f"truck com confiança >= {limiar}", {img: img in com_truck for img in gabarito})


if __name__ == "__main__":
    main()
