"""Detector de objetos pré-treinado no COCO (Faster R-CNN do torchvision). Nenhum treino aqui."""

import torch
from PIL import Image
from torchvision.models.detection import (
    FasterRCNN_ResNet50_FPN_V2_Weights,
    fasterrcnn_resnet50_fpn_v2,
)
from torchvision.transforms.functional import to_tensor


def carregar_modelo(dispositivo: str = "cuda"):
    """Baixa (na 1ª vez) os pesos já treinados e devolve o modelo e os nomes das 80 classes."""
    pesos = FasterRCNN_ResNet50_FPN_V2_Weights.DEFAULT
    modelo = fasterrcnn_resnet50_fpn_v2(weights=pesos)
    modelo.eval()  # modo de uso, não de treino
    modelo.to(dispositivo)  # copia os pesos para a GPU
    categorias = pesos.meta["categories"]  # índice -> nome: 3 -> "car", 8 -> "truck"...
    return modelo, categorias


@torch.no_grad()  # só forward: não guarda nada para o backprop
def detectar(modelo, categorias, imagem: Image.Image, dispositivo: str = "cuda", limiar=0.3):
    """Devolve a lista de objetos achados com confiança >= limiar."""
    x = to_tensor(imagem.convert("RGB")).to(dispositivo)  # pixels 0-255 -> números 0-1
    saida = modelo([x])[0]  # o modelo recebe uma lista de imagens (um batch)
    achados = []
    trios = zip(saida["boxes"], saida["labels"], saida["scores"], strict=True)
    for caixa, classe, conf in trios:
        if conf >= limiar:
            x1, y1, x2, y2 = caixa.tolist()
            achados.append(
                {
                    "classe": categorias[classe],
                    "confianca": round(conf.item(), 3),
                    "x1": round(x1),
                    "y1": round(y1),
                    "x2": round(x2),
                    "y2": round(y2),
                }
            )
    return achados
