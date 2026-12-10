"""Rastreamento: liga as caixas de quadros seguidos em trilhas. Uma trilha = um caminhão.

Funções puras: entram caixas, saem trilhas. Nada de imagem nem de modelo aqui.
"""

from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import linear_sum_assignment

Caixa = tuple[float, float, float, float]  # (x1, y1, x2, y2), em pixels
ALFA = 0.5  # quanto a velocidade medida agora pesa na velocidade da trilha (filtro α-β)


def area(c: Caixa) -> float:
    return max(0.0, c[2] - c[0]) * max(0.0, c[3] - c[1])


def intersecao(a: Caixa, b: Caixa) -> float:
    """Área do retângulo comum: o mais à direita dos x1 até o mais à esquerda dos x2 (idem y)."""
    return area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))


def iou(a: Caixa, b: Caixa) -> float:
    """Intersecção sobre união: 0 = nem encostam, 1 = idênticas."""
    inter = intersecao(a, b)
    uniao = area(a) + area(b) - inter
    return inter / uniao if uniao > 0 else 0.0


def remover_duplicadas(deteccoes: list[tuple[Caixa, float]], limite=0.7) -> list[Caixa]:
    """NMS guloso: da mais confiante para a menos, descarta a caixa que está quase toda
    dentro de uma já aceita (caixa da cabine dentro da caixa do caminhão inteiro)."""
    aceitas: list[Caixa] = []
    for caixa, _ in sorted(deteccoes, key=lambda d: d[1], reverse=True):
        dentro = any(intersecao(caixa, a) / min(area(caixa), area(a)) >= limite for a in aceitas)
        if not dentro:
            aceitas.append(caixa)
    return aceitas


@dataclass
class Trilha:
    id: int
    quadros: list[str] = field(default_factory=list)  # nome da imagem em que apareceu
    caixas: list[Caixa] = field(default_factory=list)
    sem_ver: int = 0  # quadros seguidos sem achar par
    velocidade: Caixa = (0.0, 0.0, 0.0, 0.0)  # pixels por quadro, para cada coordenada
    filha: bool = False  # nasceu dentro de outra trilha: é rastreada, mas não conta

    def prevista(self) -> Caixa:
        """Onde a caixa deveria estar agora: última posição + velocidade × quadros passados."""
        passos = self.sem_ver + 1
        return tuple(c + v * passos for c, v in zip(self.caixas[-1], self.velocidade, strict=True))

    def adicionar(self, quadro: str, caixa: Caixa) -> None:
        if self.caixas:  # já tinha posição: mede o quanto andou e atualiza a velocidade
            passos = self.sem_ver + 1
            medida = [(n - a) / passos for n, a in zip(caixa, self.caixas[-1], strict=True)]
            self.velocidade = tuple(
                ALFA * m + (1 - ALFA) * v for m, v in zip(medida, self.velocidade, strict=True)
            )
        self.quadros.append(quadro)
        self.caixas.append(caixa)
        self.sem_ver = 0

    def melhor_quadro(self) -> str:
        """O quadro com a maior caixa: o caminhão mais perto, mostrando mais os eixos."""
        i = max(range(len(self.caixas)), key=lambda k: area(self.caixas[k]))
        return self.quadros[i]


def associar(trilhas: list[Trilha], caixas: list[Caixa], iou_minimo=0.1):
    """Problema de atribuição (algoritmo húngaro): liga cada trilha a no máximo uma caixa,
    maximizando a soma dos IoU entre a caixa PREVISTA da trilha e a caixa nova.
    Devolve (pares, trilhas sem par, caixas sem par)."""
    if not trilhas or not caixas:
        return [], list(range(len(trilhas))), list(range(len(caixas)))

    custo = np.array([[1 - iou(t.prevista(), c) for c in caixas] for t in trilhas])
    linhas, colunas = linear_sum_assignment(custo)  # mínimo custo = máximo IoU

    pares = [(t, c) for t, c in zip(linhas, colunas, strict=True) if 1 - custo[t, c] >= iou_minimo]
    usadas_t = {t for t, _ in pares}
    usadas_c = {c for _, c in pares}
    sem_par_t = [t for t in range(len(trilhas)) if t not in usadas_t]
    sem_par_c = [c for c in range(len(caixas)) if c not in usadas_c]
    return pares, sem_par_t, sem_par_c


def dentro_de_outra(caixa: Caixa, trilhas: list[Trilha], limite: float) -> bool:
    """A caixa tem pelo menos `limite` da sua área dentro da última caixa de alguma trilha?"""
    if area(caixa) == 0:
        return True
    return any(intersecao(caixa, t.caixas[-1]) / area(caixa) >= limite for t in trilhas)


def rastrear(
    quadros: list[tuple[str, list[tuple[Caixa, float]]]],
    iou_minimo=0.1,
    tolerancia=3,
    minimo_quadros=3,
    dentro=0.5,
) -> list[Trilha]:
    """quadros: [(nome, [(caixa, confianca), ...]), ...] em ordem de tempo, INCLUSIVE os
    quadros sem nenhuma caixa (eles contam para a tolerância)."""
    ativas: list[Trilha] = []
    terminadas: list[Trilha] = []
    proximo_id = 1

    for nome, deteccoes in quadros:
        caixas = remover_duplicadas(deteccoes)
        pares, sem_par_t, sem_par_c = associar(ativas, caixas, iou_minimo)

        for t, c in pares:  # continuou: a caixa é a mesma trilha
            ativas[t].adicionar(nome, caixas[c])
        for t in sem_par_t:  # sumiu neste quadro: pode ser o detector piscando
            ativas[t].sem_ver += 1
        for c in sem_par_c:  # caixa nova: nasce uma trilha (caminhão entrando)
            # Regra 3: um caminhão não nasce dentro de outro. A caixa vira trilha "filha":
            # seguimos ela (senão ela renasceria no quadro seguinte), mas ela nunca conta.
            nova = Trilha(proximo_id, filha=dentro_de_outra(caixas[c], ativas, dentro))
            nova.adicionar(nome, caixas[c])
            ativas.append(nova)
            proximo_id += 1

        terminadas += [t for t in ativas if t.sem_ver > tolerancia]  # sumiu de vez: morreu
        ativas = [t for t in ativas if t.sem_ver <= tolerancia]

    todas = terminadas + ativas
    confirmadas = [
        t for t in todas if len(t.quadros) >= minimo_quadros and not t.filha
    ]  # fantasmas e filhas fora
    return sorted(confirmadas, key=lambda t: t.id)
