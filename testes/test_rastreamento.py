"""Testes do rastreamento com caixas inventadas: nenhuma imagem, nenhum modelo."""

import pytest

from video_monitoramento_ml.rastreamento import iou, rastrear, remover_duplicadas


def caixa_em(x: float, largura: float = 400) -> tuple[float, float, float, float]:
    """Caixa de um caminhão com o canto esquerdo em x (a altura não importa aqui)."""
    return (x, 100, x + largura, 400)


def quadros(*listas_de_caixas):
    """Monta [(nome, [(caixa, confianca)])] com nomes q00, q01... e confiança 0.9."""
    return [(f"q{i:02d}", [(c, 0.9) for c in caixas]) for i, caixas in enumerate(listas_de_caixas)]


# --- geometria ---------------------------------------------------------------


def test_iou_identicas_separadas_e_metade():
    assert iou(caixa_em(0), caixa_em(0)) == 1.0
    assert iou(caixa_em(0), caixa_em(1000)) == 0.0
    # deslocada de meia largura: interseção = 200 de largura, união = 600 -> 1/3
    assert iou(caixa_em(0), caixa_em(200)) == pytest.approx(1 / 3)


def test_caixa_da_cabine_dentro_do_caminhao_e_removida():
    caminhao = ((0, 100, 800, 400), 0.95)
    cabine = ((450, 120, 780, 390), 0.60)  # pequena, toda dentro da grande
    assert remover_duplicadas([caminhao, cabine]) == [caminhao[0]]


def test_dois_caminhoes_lado_a_lado_ficam_os_dois():
    a, b = (caixa_em(0), 0.9), (caixa_em(600), 0.8)
    assert len(remover_duplicadas([a, b])) == 2


# --- rastreamento ------------------------------------------------------------


def test_caminhao_parado_e_uma_trilha():
    trilhas = rastrear(quadros(*[[caixa_em(400)]] * 10))
    assert len(trilhas) == 1
    assert len(trilhas[0].quadros) == 10


def test_caminhao_andando_continua_a_mesma_trilha():
    # anda 100 px por quadro: caixas seguidas ainda se sobrepõem bastante
    seq = [[caixa_em(800 - 100 * i)] for i in range(8)]
    trilhas = rastrear(quadros(*seq))
    assert len(trilhas) == 1


def test_dois_caminhoes_ao_mesmo_tempo_sao_duas_trilhas():
    # como no vídeo das 17:06: A sai pela esquerda enquanto B aparece à direita
    seq = [[caixa_em(500 - 100 * i), caixa_em(850)] for i in range(6)]
    trilhas = rastrear(quadros(*seq))
    assert len(trilhas) == 2


def test_detector_piscando_nao_quebra_a_trilha():
    c = [caixa_em(400)]
    trilhas = rastrear(quadros(c, c, c, [], [], c, c, c))  # 2 quadros sem nada no meio
    assert len(trilhas) == 1
    assert len(trilhas[0].quadros) == 6


def test_sumiu_de_vez_e_voltou_e_outro_caminhao():
    c = [caixa_em(400)]
    trilhas = rastrear(quadros(c, c, c, [], [], [], [], [], c, c, c))  # 5 > tolerância 3
    assert len(trilhas) == 2


def test_caixa_fantasma_de_um_quadro_e_ignorada():
    c = [caixa_em(400)]
    fantasma = caixa_em(1000, largura=100)
    trilhas = rastrear(quadros(c, c + [fantasma], c, c))
    assert len(trilhas) == 1


def test_caminhao_saindo_e_outro_entrando_longe_nao_sao_ligados():
    # no mesmo instante, um some na esquerda e outro surge na direita: IoU 0, não liga
    seq = [[caixa_em(0)]] * 4 + [[caixa_em(1000)]] * 4
    trilhas = rastrear(quadros(*seq), tolerancia=0)
    assert len(trilhas) == 2


def test_melhor_quadro_e_o_da_maior_caixa():
    seq = [[caixa_em(400, largura=w)] for w in (200, 300, 500, 350)]
    trilhas = rastrear(quadros(*seq))
    assert trilhas[0].melhor_quadro() == "q02"


# --- Regra 1: previsão de movimento ------------------------------------------


def test_caminhao_rapido_que_some_um_quadro_continua_pela_previsao():
    # anda 250 px por quadro e some no quadro 4. Na volta (x=1250), a última caixa vista
    # (x=750) nem encosta nela: só a posição PREVISTA (última + velocidade × 2) acha o par.
    trilhas = rastrear(
        quadros(
            [caixa_em(0)], [caixa_em(250)], [caixa_em(500)], [caixa_em(750)], [], [caixa_em(1250)]
        )
    )
    assert len(trilhas) == 1
    assert len(trilhas[0].quadros) == 5


# --- Regra 3: caminhão não nasce dentro de outro -----------------------------

GRANDE = (0, 100, 800, 400)


def test_caixa_que_nasce_dentro_de_outra_e_filha_e_nao_conta():
    dentro = (560, 100, 960, 400)  # 60% da área dentro da GRANDE (o NMS só tira de 70%)
    fora = (900, 100, 1300, 400)  # depois ela se afasta, mas continua sendo a filha
    trilhas = rastrear(
        quadros([GRANDE], [GRANDE, dentro], [GRANDE, dentro], [GRANDE, fora], [GRANDE, fora])
    )
    assert [len(t.quadros) for t in trilhas] == [5]


def test_caixa_que_nasce_pouco_dentro_de_outra_conta():
    vizinha = (650, 100, 1050, 400)  # só 37% dentro: é outro caminhão encostado
    trilhas = rastrear(quadros(*[[GRANDE, vizinha]] * 4))
    assert len(trilhas) == 2
