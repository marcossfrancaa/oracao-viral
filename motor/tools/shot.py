#!/usr/bin/env python3
"""Folha de contato: 16 quadros do vídeo numa imagem só, pra conferir antes de renderizar.

Uso: python ../../motor/tools/shot.py                 (a capa + 15 quadros espalhados)
     python ../../motor/tools/shot.py 3.2 7.5 12      (só esses instantes)
Sai em render/folha.png
"""
import os
import sys

from PIL import Image, ImageDraw

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.dirname(MOTOR)
RAIZ = os.path.abspath(os.environ.get("PROJETO") or os.getcwd())   # pasta do vídeo (rode de dentro dela)
sys.path.insert(0, os.path.join(MOTOR, "film"))
from film import FORMATO, Filme  # noqa: E402


def main():
    f = Filme()
    # o primeiro é sempre o 0 s: é a capa do vídeo, tem que estar bonita
    ts = [float(a) for a in sys.argv[1:]] or [0.0] + [f.DUR * (i + 0.5) / 15 for i in range(15)]
    cols = 4 if len(ts) > 3 else len(ts)
    linhas = (len(ts) + cols - 1) // cols
    w, h = (480, 270) if FORMATO == "horizontal" else (270, 480)
    folha = Image.new("RGB", (cols * w, linhas * (h + 30)), (20, 20, 28))
    d = ImageDraw.Draw(folha)
    for i, t in enumerate(ts):
        q = f.quadro(t).resize((w, h), Image.LANCZOS)
        x, y = (i % cols) * w, (i // cols) * (h + 30)
        folha.paste(q, (x, y + 30))
        d.text((x + 8, y + 8), "CAPA (0 s)" if t == 0 else f"{t:5.2f}s", fill=(255, 255, 255))
    os.makedirs(os.path.join(RAIZ, "render"), exist_ok=True)
    saida = os.path.join(RAIZ, "render", "folha.png")
    folha.save(saida)
    print(saida)


if __name__ == "__main__":
    main()
