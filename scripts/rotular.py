"""Mostra as imagens uma a uma e grava o rótulo escolhido no teclado em rotulos.csv.

Teclas: 1 caminhao · 2 picape · 3 carro · 4 moto · 5 pessoa_bicho · 0 vazio
        z desfaz a última · Esc sai
Salva a cada tecla. Se rodar de novo, continua de onde parou.

Uso: uv run python scripts/rotular.py data/jpg
"""

import csv
import sys
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

ROTULOS = {
    "1": "caminhao",
    "2": "picape",
    "3": "carro",
    "4": "moto",
    "5": "pessoa_bicho",
    "0": "vazio",
}


def carregar(arquivo: Path) -> dict[str, str]:
    """Lê os rótulos já feitos: {img: rotulo}."""
    if not arquivo.exists():
        return {}
    with open(arquivo, newline="") as f:
        return {linha["img"]: linha["rotulo"] for linha in csv.DictReader(f)}


def salvar(arquivo: Path, rotulos: dict[str, str]) -> None:
    with open(arquivo, "w", newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(["img", "rotulo"])
        for img, rotulo in rotulos.items():
            escritor.writerow([img, rotulo])


def main() -> None:
    pasta = Path(sys.argv[1])
    arquivo = pasta / "rotulos.csv"
    rotulos = carregar(arquivo)
    imagens = sorted(p.name for p in pasta.glob("*.jpg"))
    pendentes = [img for img in imagens if img not in rotulos]
    feitas: list[str] = []  # ordem em que foram rotuladas nesta sessão, para o "z"

    janela = tk.Tk()
    tela = tk.Label(janela)
    tela.pack()
    legenda = "  ·  ".join(f"{k} {v}" for k, v in ROTULOS.items()) + "  ·  z desfaz  ·  Esc sai"
    tk.Label(janela, text=legenda, font=("Arial", 14)).pack()

    def mostrar() -> None:
        if not pendentes:
            print(f"Fim: {len(rotulos)} de {len(imagens)} imagens rotuladas em {arquivo}")
            janela.destroy()
            return
        img = pendentes[0]
        foto = ImageTk.PhotoImage(Image.open(pasta / img))
        tela.configure(image=foto)
        tela.image = foto  # guarda a referência, senão o Python apaga a imagem da memória
        janela.title(f"{img}  ({len(rotulos) + 1}/{len(imagens)})")

    def tecla(evento: tk.Event) -> None:
        if evento.char in ROTULOS and pendentes:
            img = pendentes.pop(0)
            rotulos[img] = ROTULOS[evento.char]
            feitas.append(img)
        elif evento.char == "z" and feitas:
            img = feitas.pop()
            del rotulos[img]
            pendentes.insert(0, img)
        elif evento.keysym == "Escape":
            janela.destroy()
            return
        else:
            return
        salvar(arquivo, rotulos)
        mostrar()

    janela.bind("<Key>", tecla)
    mostrar()
    janela.mainloop()


if __name__ == "__main__":
    main()
