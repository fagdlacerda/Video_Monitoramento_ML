"""Extrai quadros de um vídeo do gravador (.dav) como JPEG, com o horário real no nome."""

from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path

import av


def horario_do_quadro(pts: int, time_base) -> datetime:
    """pts × time_base = segundos desde 1970.

    O gravador grava a hora LOCAL como se fosse UTC, então lemos em UTC e tiramos o fuso:
    o resultado é a hora do relógio da Draga, seja qual for o fuso desta máquina.
    """
    segundos = float(pts * time_base)
    return datetime.fromtimestamp(segundos, UTC).replace(tzinfo=None)


def extrair_quadros(
    video: Path, pasta_saida: Path, a_cada: float = 1.0, prefixo: str = ""
) -> list[tuple[Path, datetime]]:
    """Salva 1 quadro a cada `a_cada` segundos e devolve [(caminho, horario), ...]."""
    pasta_saida.mkdir(parents=True, exist_ok=True)
    salvos = []
    passo = Fraction(str(a_cada))  # "0.2" -> exatamente 1/5 (o float 0.2 não é exato)
    proximo = None  # horário (em segundos) a partir do qual salvamos o próximo quadro

    with av.open(str(video)) as conteiner:
        stream = conteiner.streams.video[0]
        for quadro in conteiner.decode(stream):  # decodifica TODOS (os quadros são diferenças)
            if quadro.pts is None:
                continue
            t = quadro.pts * stream.time_base  # Fraction exata: sem erro de arredondamento
            if proximo is not None and t < proximo:
                continue  # ainda não passou o intervalo: pula este quadro

            horario = horario_do_quadro(quadro.pts, stream.time_base)
            ms = horario.microsecond // 1000
            nome = f"{prefixo}{horario:%Y-%m-%d_%H-%M-%S}_{ms:03d}.jpg"
            caminho = pasta_saida / nome
            quadro.to_image().save(caminho, quality=90)  # quadro -> imagem Pillow -> JPEG

            salvos.append((caminho, horario))
            proximo = t + passo

    return salvos
