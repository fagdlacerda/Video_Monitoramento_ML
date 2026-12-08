"""Conta os caminhões de uma pasta de quadros: rastreia as caixas 'truck' do deteccoes.csv.

Uso: uv run python scripts/rastrear.py data/quadros [limiar] [quadros_por_segundo]
Imprime só o resumo: um bloco por trecho gravado, com uma linha por caminhão.
"""

import csv
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from video_monitoramento_ml.rastreamento import rastrear

# "cam3_2024-09-26_17-25-19_000.jpg" -> prefixo "cam3_", horário 2024-09-26 17:25:19.000
NOME = re.compile(r"^(.*?)(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})_(\d{3})\.jpg$")
PAUSA = 10  # segundos sem quadro = a câmera parou de gravar: começa outro trecho
TOLERANCIA_S = 3  # segundos que uma trilha pode ficar sem caixa antes de morrer
VIDA_MINIMA_S = 2  # segundos que uma trilha precisa durar para contar como caminhão


def horario(nome: str) -> tuple[str, datetime]:
    prefixo, data_hora, ms = NOME.match(nome).groups()
    return prefixo, datetime.strptime(f"{data_hora}_{ms}", "%Y-%m-%d_%H-%M-%S_%f")


def main() -> None:
    pasta = Path(sys.argv[1])
    limiar = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    fps = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    tolerancia = round(TOLERANCIA_S * fps)  # segundos -> quadros
    minimo_quadros = round(VIDA_MINIMA_S * fps)

    caixas = defaultdict(list)  # nome do quadro -> [(caixa, confianca)]
    with open(pasta / "deteccoes.csv", newline="") as f:
        for d in csv.DictReader(f):
            if d["classe"] == "truck" and float(d["confianca"]) >= limiar:
                caixa = tuple(float(d[k]) for k in ("x1", "y1", "x2", "y2"))
                caixas[d["img"]].append((caixa, float(d["confianca"])))

    # todos os quadros, inclusive os vazios, em ordem de câmera e de tempo
    nomes = sorted(p.name for p in pasta.glob("*.jpg"))
    nomes.sort(key=horario)

    # corta em trechos: muda a câmera ou a gravação pausou
    trechos: list[list[str]] = []
    for nome in nomes:
        cam, t = horario(nome)
        if trechos:
            cam_ant, t_ant = horario(trechos[-1][-1])
            if cam == cam_ant and (t - t_ant).total_seconds() <= PAUSA:
                trechos[-1].append(nome)
                continue
        trechos.append([nome])

    total = 0
    for trecho in trechos:
        quadros = [(nome, caixas[nome]) for nome in trecho]
        trilhas = rastrear(quadros, tolerancia=tolerancia, minimo_quadros=minimo_quadros)
        if not trilhas:
            continue
        total += len(trilhas)
        inicio, fim = horario(trecho[0])[1], horario(trecho[-1])[1]
        print(f"{inicio:%Y-%m-%d %H:%M:%S} → {fim:%H:%M:%S}: {len(trilhas)} caminhão(ões)")
        for t in trilhas:
            entra, sai = horario(t.quadros[0])[1], horario(t.quadros[-1])[1]
            print(
                f"   #{t.id}  {entra:%H:%M:%S} → {sai:%H:%M:%S}  melhor quadro: {t.melhor_quadro()}"
            )

    print(f"\n{len(nomes)} quadros, {len(trechos)} trechos, {total} caminhões")
    print(f"(truck >= {limiar}, {fps:g} quadros/s, tolerância {tolerancia} quadros, ", end="")
    print(f"vida mínima {minimo_quadros} quadros)")


if __name__ == "__main__":
    main()
