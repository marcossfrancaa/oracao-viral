#!/usr/bin/env python3
"""Gera as imagens das cenas (cenas.json) com IA e salva em imagens/<id>.png.

Cada prompt é montado assim (sempre em inglês, sem proporção no texto):
  prompt da cena + quem aparece (descrição fixa dos personagens) + estilo do canal
  + "no text, no letters, no watermark, no logos"
e todos ficam em imagens/PROMPTS.md, um bloco por cena, pra copiar se precisar.

Provedores (--provedor, o padrão "auto" escolhe na ordem):
  gemini   Google Gemini (Nano Banana) com a SUA chave GEMINI_API_KEY no .env.
           Aceita imagem de referência ("ref" na cena) pra manter o mesmo rosto.
  openai   OpenAI gpt-image com a SUA chave OPENAI_API_KEY no .env.
  manual   Só escreve o PROMPTS.md. Você (ou a ferramenta de imagem conectada
           ao Claude) gera e salva cada uma como imagens/<id>.png.
  teste    Paisagens desenhadas em código, só pra testar a montagem sem gastar.

Uso (de dentro da pasta do vídeo):
  python ../../motor/tools/imagens.py                 gera as que faltam
  python ../../motor/tools/imagens.py --so c04 c07    refaz só essas
  python ../../motor/tools/imagens.py --provedor manual
Depois de gerar, o Claude ABRE cada imagem e confere (veja o Passo 4 do SKILL.md).
"""
import argparse
import base64
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request

import numpy as np
from PIL import Image, ImageFilter

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.dirname(MOTOR)
RAIZ = os.path.abspath(os.environ.get("PROJETO") or os.getcwd())   # pasta do vídeo (rode de dentro dela)
sys.path.insert(0, os.path.join(MOTOR, "film"))
from film import FORMATO, H, W  # noqa: E402  (em pé ou deitado, igual ao vídeo)
DEITADO = FORMATO == "horizontal"
NEGATIVO = "no text, no letters, no words, no watermark, no logos, no captions, no frames, no borders"
# composição que vale pra qualquer cena: o texto do vídeo (título, legenda, palavra do comentário, "siga")
# fica na faixa de cima; rosto ou sujeito ali fica tampado. E a faixa de baixo é da interface do app.
COMPOSICAO = ("faces and the main subject placed in the middle of the frame, the top third is clean simple "
              "background with no faces and no important details")


def carregar_env():
    for pasta in (RAIZ, SKILL):
        p = os.path.join(pasta, ".env")
        if os.path.exists(p):
            for linha in open(p, encoding="utf-8"):
                linha = linha.strip()
                if linha and not linha.startswith("#") and "=" in linha:
                    k, v = linha.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def montar(c, cfg):
    partes = [c["prompt"].strip().rstrip(".")]
    for nome in c.get("quem", []):
        desc = cfg.get("personagens", {}).get(nome)
        if desc:
            partes.append(desc.strip().rstrip("."))
    if cfg.get("estilo"):
        partes.append(cfg["estilo"].strip().rstrip("."))
    partes.append(COMPOSICAO)
    partes.append(NEGATIVO)
    return ". ".join(partes) + "."


def escreve_prompts(cfg):
    os.makedirs(os.path.join(RAIZ, "imagens"), exist_ok=True)
    linhas = ["# Prompts das imagens", "",
              ("Um bloco por cena. Gere cada imagem DEITADA (paisagem) e salve como imagens/<id>.png." if DEITADO else
               "Um bloco por cena. Gere cada imagem EM PÉ (retrato) e salve como imagens/<id>.png."), ""]
    for c in cfg["cenas"]:
        linhas += [f"## {c['id']}" + (f" (mesmo rosto de {c['ref']})" if c.get("ref") else
                   f" (mesmo rosto da foto {os.path.basename(c['ref_arquivo'])} do elenco)" if c.get("ref_arquivo") else ""),
                   "", "```", montar(c, cfg), "```", ""]
    p = os.path.join(RAIZ, "imagens", "PROMPTS.md")
    open(p, "w", encoding="utf-8").write("\n".join(linhas))
    return p


def _post(url, corpo, cab):
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(), method="POST",
                                 headers=dict({"Content-Type": "application/json"}, **cab))
    for tentativa in range(3):
        try:
            with urllib.request.urlopen(req, timeout=240) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")[:300]
            if e.code in (429, 500, 503) and tentativa < 2:
                time.sleep(8 * (tentativa + 1))
                continue
            raise SystemExit(f"Erro {e.code} do provedor de imagem: {msg}")


def gemini(prompt, saida, ref=None):
    modelo = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
    partes = []
    if ref and os.path.exists(ref):
        partes.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(open(ref, "rb").read()).decode()}})
        prompt = "Keep the same people, faces, clothes and lighting as the reference image. " + prompt
    partes.append({"text": prompt})
    corpo = {"contents": [{"parts": partes}],
             "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9" if DEITADO else "9:16"}}}
    r = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent", corpo,
              {"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for p in r.get("candidates", [{}])[0].get("content", {}).get("parts", []):
        dado = (p.get("inline_data") or p.get("inlineData") or {}).get("data")
        if dado:
            open(saida, "wb").write(base64.b64decode(dado))
            return
    raise SystemExit(f"O Gemini não devolveu imagem pra {os.path.basename(saida)} (pode ter recusado o prompt).")


def openai(prompt, saida, ref=None):
    corpo = {"model": os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1"), "prompt": prompt, "size": "1536x1024" if DEITADO else "1024x1536", "n": 1}
    r = _post("https://api.openai.com/v1/images/generations", corpo,
              {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]})
    open(saida, "wb").write(base64.b64decode(r["data"][0]["b64_json"]))


# ------------------------------------------------------------------ teste (sem IA)
def _ruido(w, semente, oitavas=5):
    rnd = np.random.default_rng(semente)
    x = np.linspace(0, 1, w)
    y = np.zeros(w)
    for o in range(oitavas):
        f = 2 ** o * 2
        fase = rnd.uniform(0, 6.28, 3)
        y += sum(np.sin(x * f * math.pi * (1 + i * 0.37) + fase[i]) for i in range(3)) / (3 * 1.9 ** o)
    return y


def teste(prompt, saida, ref=None, semente=0):
    """Paisagem desenhada em código (céu, sol, montanhas, névoa, água, cruz) só pra testar."""
    import re
    p = " " + " ".join(re.findall(r"[a-z]+", prompt.lower().split(". ")[0])) + " "   # só a cena, palavra por palavra
    tem = lambda *ks: any(f" {k} " in p or f" {k}s " in p for k in ks)
    w, h = (960, 540) if DEITADO else (540, 960)
    noite = tem("night", "star")
    por = tem("sunset", "dusk", "sunrise", "dawn", "golden")
    topo = np.array([20, 24, 60] if noite else [255, 196, 120] if por else [120, 170, 230])
    meio = np.array([60, 50, 110] if noite else [255, 150, 90] if por else [255, 214, 150])
    yy = np.linspace(0, 1, h)[:, None, None]
    img = topo * (1 - yy) + meio * yy
    img = np.repeat(img, w, axis=1).astype(np.float32)
    sx, sy = w * (0.3 + 0.4 * ((semente * 37) % 10) / 10), h * 0.28
    Y, X = np.mgrid[0:h, 0:w]
    dist = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2)
    sol = np.array([255, 250, 225]) if not noite else np.array([235, 235, 255])
    img += (np.exp(-dist / 120) * 0.9)[..., None] * sol * 0.7
    img[dist < 34] = sol
    camadas = 4 if tem("mountain", "valley", "hill", "cliff", "summit") else 2
    base = h * (0.52 if camadas == 4 else 0.62)
    for i in range(camadas):
        alt = base + i * h * 0.08 + _ruido(w, semente * 10 + i) * h * (0.09 - i * 0.015)
        cor = (np.array([40, 40, 70]) if noite else np.array([90, 70, 90])) * (0.55 + 0.45 * (camadas - i) / camadas)
        cor = cor * (1 - i * 0.18) + (meio * 0.35) * (1 - i / camadas)
        verde = tem("field", "meadow", "pasture", "garden", "grass", "forest") and i == camadas - 1
        if verde:
            cor = np.array([70, 120, 60])
        mask = Y > alt[None, :]
        img[mask] = img[mask] * 0.15 + cor * 0.85
        nevoa = np.exp(-np.abs(Y - alt[None, :]) / 22) * 0.35
        img = img * (1 - nevoa[..., None]) + (meio * 0.9 + 25) * nevoa[..., None]
    if tem("water", "lake", "river", "sea", "stream"):
        lago = Y > h * 0.8
        img[lago] = img[lago] * 0.4 + np.array([150, 170, 200]) * 0.6
        brilho = np.exp(-np.abs(X - sx) / 18) * (Y > h * 0.8)
        img += brilho[..., None] * sol * 0.5
    if tem("cross"):
        cx, cy = int(w * 0.5), int(h * 0.48)
        img[cy - 140:cy + 60, cx - 9:cx + 9] = [40, 28, 25]
        img[cy - 100:cy - 82, cx - 55:cx + 55] = [40, 28, 25]
    if tem("path", "road"):
        for yv in range(int(h * 0.62), h):
            k = (yv - h * 0.62) / (h * 0.38)
            meia = 6 + 120 * k
            xc = w / 2 + math.sin(k * 3) * 40
            img[yv, int(max(0, xc - meia)):int(min(w, xc + meia))] = img[yv, int(max(0, xc - meia)):int(min(w, xc + meia))] * 0.4 + np.array([235, 205, 150]) * 0.6
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    im.resize((W, H), Image.BICUBIC).save(saida)


PROVEDORES = {"gemini": gemini, "openai": openai, "teste": teste}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provedor", default="auto", choices=["auto", "gemini", "openai", "manual", "teste"])
    ap.add_argument("--so", nargs="*", help="ids das cenas pra refazer")
    a = ap.parse_args()
    carregar_env()
    cfg = json.load(open(os.path.join(RAIZ, "cenas.json"), encoding="utf-8"))
    import elenco                                   # elenco fixo do canal (opcional): mesmo rosto e roupa em todo vídeo
    falas = os.path.join(RAIZ, "falas.json")
    fcfg = json.load(open(falas, encoding="utf-8")) if os.path.exists(falas) else {}
    cfg = elenco.aplica_cenas(cfg, elenco.carrega({**fcfg, **cfg}, RAIZ), RAIZ)
    print("prompts:", escreve_prompts(cfg))
    prov = a.provedor
    if prov == "auto":
        prov = "gemini" if os.environ.get("GEMINI_API_KEY") else "openai" if os.environ.get("OPENAI_API_KEY") else "manual"
    if prov == "manual":
        faltam = [c["id"] for c in cfg["cenas"] if not any(os.path.exists(os.path.join(RAIZ, "imagens", c["id"] + e))
                                                          for e in (".png", ".jpg", ".jpeg", ".webp"))]
        print("Sem chave de imagem no .env: gere com os prompts acima e salve como imagens/<id>.png.")
        print("Faltam:", ", ".join(faltam) if faltam else "nenhuma")
        return
    for i, c in enumerate(cfg["cenas"]):
        saida = os.path.join(RAIZ, "imagens", c["id"] + ".png")
        if os.path.exists(saida) and not (a.so and c["id"] in a.so):
            continue
        if a.so and c["id"] not in a.so:
            continue
        ref = os.path.join(RAIZ, "imagens", c["ref"] + ".png") if c.get("ref") else c.get("ref_arquivo")
        print(f"{c['id']}  {prov} ...", flush=True)
        if prov == "teste":
            teste(montar(c, cfg), saida, ref, semente=i + 1)
        else:
            PROVEDORES[prov](montar(c, cfg), saida, ref)
    print("Pronto. Agora abra cada imagem e confira antes de montar o vídeo.")


if __name__ == "__main__":
    main()
