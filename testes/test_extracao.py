"""Testes da extração de quadros, com um vídeo minúsculo gerado aqui (sem os vídeos reais)."""

import time
from datetime import datetime
from fractions import Fraction

import av
from PIL import Image

from video_monitoramento_ml.extracao import extrair_quadros, horario_do_quadro

MS = Fraction(1, 1000)  # time_base do gravador: pts em milissegundos
INICIO = 1727258334000  # pts real do vídeo de 25/09/2024 -> 09:58:54 no relógio da Draga


def criar_video(caminho, tempos_ms: list[int]) -> None:
    """Escreve um vídeo 64x48 com um quadro em cada tempo (ms depois de INICIO)."""
    with av.open(str(caminho), "w") as conteiner:
        stream = conteiner.add_stream("mpeg4")
        stream.width, stream.height, stream.pix_fmt = 64, 48, "yuv420p"
        stream.codec_context.time_base = MS
        for i, ms in enumerate(tempos_ms):
            imagem = Image.new("RGB", (64, 48), (i * 10 % 256, 0, 0))  # cor diferente a cada quadro
            quadro = av.VideoFrame.from_image(imagem)
            quadro.pts, quadro.time_base = INICIO + ms, MS
            for pacote in stream.encode(quadro):
                conteiner.mux(pacote)
        for pacote in stream.encode():  # esvazia o que ficou no codificador
            conteiner.mux(pacote)


def test_horario_do_quadro_e_a_hora_da_draga():
    assert horario_do_quadro(INICIO, MS) == datetime(2024, 9, 25, 9, 58, 54)


def test_horario_nao_depende_do_fuso_da_maquina(monkeypatch):
    monkeypatch.setenv("TZ", "Asia/Tokyo")  # finge que a máquina está no Japão
    time.tzset()
    try:
        assert horario_do_quadro(INICIO, MS) == datetime(2024, 9, 25, 9, 58, 54)
    finally:
        monkeypatch.undo()
        time.tzset()


def test_um_quadro_por_segundo_e_pulo_da_camera_parada(tmp_path):
    # 5 quadros por segundo durante 3 s; a câmera para; volta 15 s depois do início, por 1 s
    tempos = list(range(0, 3000, 200)) + list(range(15000, 16000, 200))
    video = tmp_path / "teste.mkv"
    criar_video(video, tempos)

    salvos = extrair_quadros(video, tmp_path / "quadros", a_cada=1.0, prefixo="cam3_")

    nomes = [caminho.name for caminho, _ in salvos]
    assert nomes == [
        "cam3_2024-09-25_09-58-54_000.jpg",
        "cam3_2024-09-25_09-58-55_000.jpg",
        "cam3_2024-09-25_09-58-56_000.jpg",
        "cam3_2024-09-25_09-59-09_000.jpg",  # primeiro quadro depois do pulo
    ]
    assert all(caminho.exists() for caminho, _ in salvos)


def test_varios_quadros_por_segundo_nao_sobrescrevem(tmp_path):
    video = tmp_path / "teste.mkv"
    criar_video(video, list(range(0, 1000, 100)))  # 10 quadros em 1 s

    salvos = extrair_quadros(video, tmp_path / "quadros", a_cada=0.2)

    assert [c.name[-7:] for c, _ in salvos] == [
        "000.jpg",
        "200.jpg",
        "400.jpg",
        "600.jpg",
        "800.jpg",
    ]
    assert len(list((tmp_path / "quadros").glob("*.jpg"))) == 5
