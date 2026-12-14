"""film: seek(t) -> quadro pronto do vídeo de oração.

Mesma ideia do film da shorts-virais: o render pede o quadro de cada instante e o film monta. A diferença é que
aqui o fundo são imagens geradas por IA (imagens/<id>.png), e o movimento, a
luz, o título e a legenda são feitos em código:

  fundo     imagem da cena com movimento lento (zoom ou pan) e fusão curta
            pra próxima cena
  luz       raios de sol que respiram + partículas de luz subindo + vinheta
  título    cabeçalho branco com contorno preto (muda a cada parte da oração)
  legenda   palavra por palavra; a palavra falada fica amarela
  final     cartão da palavra do comentário (AMÉM) e o "siga", depois volta
            pro primeiro quadro (loop)

Tudo que é texto ou cor vem do falas.json, então serve pra qualquer língua.
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MOTOR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.environ.get("PROJETO") or os.getcwd())
VOLTA = 0.6           # segundos da volta pro começo (loop)
FUSAO = 0.35          # fusão entre cenas
AMARELO = (255, 212, 0)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)


def _formato():
    """ "vertical" (Short/Reels/TikTok 1080x1920) ou "horizontal" (vídeo normal 1920x1080):
    variável TELA ou "tela" no falas.json."""
    f = os.environ.get("TELA")
    if not f:
        try:
            import json
            f = json.load(open(os.path.join(RAIZ, "falas.json"), encoding="utf-8")).get("tela")
        except (OSError, ValueError):
            f = None
    return "horizontal" if (f or "").lower().startswith("h") else "vertical"


FORMATO = _formato()
if FORMATO == "horizontal":
    W, H = 1920, 1080
    CENTRO_X = W // 2
    TIT_Y, LEG_Y = 150, 930           # título no alto, legenda embaixo (deitado a imagem precisa do meio livre)
    TIT_TAM, TIT_MAX = 96, 1500
    LEG_TAM, LEG_MAX, LEG_MIN = 84, 1600, 76
    # palavra do comentário e "siga" no alto: o meio da imagem é do sujeito e dos rostos
    CTA_Y, CTA_TAM, SIGA_Y, SIGA_MAX = 250, 170, 300, 1200
    SEGURA = (96, 54, 1824, 1026)     # 5% de margem
else:
    W, H = 1080, 1920
    CENTRO_X = 510                    # centro da zona segura (a lateral direita é dos botões do app)
    TIT_Y, LEG_Y = 450, 600
    TIT_TAM, TIT_MAX = 104, 740
    # legenda nunca menor que LEG_MIN (~4,6% da altura): se não cabe numa linha, vai em 2
    LEG_TAM, LEG_MAX, LEG_MIN = 100, 760, 88
    # palavra do comentário e "siga" na faixa de cima, onde fica o texto: o meio e o terço
    # de baixo da imagem são do sujeito e dos rostos (o cartão nunca tampa um rosto)
    CTA_Y, CTA_TAM, SIGA_Y, SIGA_MAX = 430, 190, 540, 760
    # zona segura que vale pro TikTok E pro YouTube Shorts ao mesmo tempo (a mais apertada das duas):
    # topo 240 (barra de cima + corte 3:4 da capa no perfil), embaixo 500 (nome do perfil, descrição,
    # música e título do Shorts), direita 180 (curtir, comentar, compartilhar), esquerda 120.
    # Medidas do modelo oficial do TikTok (720x1280 escalado) e da interface do Shorts, dez/2026.
    SEGURA = (120, 240, 900, 1420)


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, k):
    return a + (b - a) * k


def suave(k):
    return k * k * (3 - 2 * k)


def back(k, s=1.6):
    """Passa um pouco do ponto e volta (chegada com pulo)."""
    u = k - 1
    return 1 + u * u * ((s + 1) * u + s)


def _sorteio(n):
    """Número fixo entre 0 e 1 pra cada n inteiro."""
    x = ((n ^ (n >> 16)) * 0x45D9F3B + 0x9E3779B9) & 0xFFFFFFFF
    x = ((x ^ (x >> 16)) * 0x45D9F3B) & 0xFFFFFFFF
    return (x ^ (x >> 16)) / 4294967296


def hexa(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


_fontes = {}


def fonte(tam, arq):
    k = (arq, int(tam))
    if k not in _fontes:
        _fontes[k] = ImageFont.truetype(arq, max(8, int(tam)))
    return _fontes[k]


class Quadro:
    """Um quadro: a imagem e as caixas de texto (o medir.py confere a zona segura)."""

    def __init__(self, img):
        self.img = img
        self.textos = []
        self.leg_tam = []    # tamanho da legenda (o medir.py confere o mínimo)

    def final(self):
        return self.img


class Roteiro:
    """Liga falas, cenas e textos no tempo (âncoras = início/fim de cada fala)."""

    def __init__(self, tl, falas, cenas):
        self.L = {l["id"]: l for l in tl["lines"]}
        self.F = {l["id"]: l for l in falas["linhas"]}
        self.ordem = [l["id"] for l in tl["lines"]]
        fim = falas.get("final", {})
        self.TE = tl["duration"] + fim.get("respiro", 1.4)
        # cenas: começam numa fala (e numa fração dela)
        lista = []
        for c in cenas["cenas"]:
            a, e = self.A(c["linha"]), self.E(c["linha"])
            lista.append(dict(c, t0=a + (e - a) * c.get("em", 0.0)))
        lista.sort(key=lambda c: c["t0"])
        lista[0]["t0"] = 0.0
        for c, prox in zip(lista, lista[1:] + [None]):
            c["t1"] = prox["t0"] if prox else self.TE + 1
        self.cenas = lista
        # títulos: cada fala pode trocar o cabeçalho
        self.titulos = [(self.A(i), self.F[i]["titulo"]) for i in self.ordem if self.F[i].get("titulo")]
        # CAPA: o primeiro quadro do vídeo é a capa. O primeiro título começa no 0 s, já inteiro;
        # "capa" no falas.json troca esse primeiro título por um texto de capa (o gancho).
        if self.titulos:
            self.titulos[0] = (0.0, (falas.get("capa") or self.titulos[0][1]).upper())
        elif falas.get("capa"):
            self.titulos = [(0.0, falas["capa"].upper())]
        ult = self.ordem[-1]
        self.cta = (self.A(ult) + 0.2, fim.get("palavra", "AMÉM"))
        self.siga = (tl["duration"] + 0.1, fim.get("siga", ""), fim.get("canal", ""))
        cortes = [c["t0"] for c in self.cenas[1:]]
        # um brilho de luz que atravessa a tela no meio das cenas mais longas (mais um "evento" pro olho)
        self.flares = [c["t0"] + (c["t1"] - c["t0"]) * 0.5 for c in self.cenas[:-1] if c["t1"] - c["t0"] >= 2.0]
        self.SOM = ([("whoosh", t) for t, _ in self.titulos[1:]] + [("brilho", t) for t in cortes[::2]] +
                    [("sino", self.cta[0]), ("brilho", self.siga[0])])
        self.MUSICA = [(0, falas.get("musica", "calma"))]
        self.HITS = []
        self.POPS = sorted(set(cortes + self.flares + [t for t, _ in self.titulos] + [t for _, t in self.SOM] + [self.cta[0]]))

    def A(self, i):
        return self.L[i]["start"]

    def E(self, i):
        return self.L[i]["end"]

    def cena(self, t):
        for i, c in enumerate(self.cenas):
            if c["t0"] <= t < c["t1"]:
                return i
        return len(self.cenas) - 1

    def titulo(self, t):
        cur = None
        for t0, txt in self.titulos:
            if t >= t0:
                cur = (t0, txt)
        return cur


def blocos(tl, max_pal=3, max_letras=14):
    """Legenda em pedaços de até 3 palavras; cada palavra guarda seu tempo (karaokê)."""
    out = []
    linhas = tl["lines"]
    for li, L in enumerate(linhas):
        prox = linhas[li + 1]["start"] if li + 1 < len(linhas) else L["end"] + 0.6
        pedacos, cur = [], []
        for w in L["words"]:
            letras = sum(len(x["w"]) + 1 for x in cur)
            if cur and (len(cur) >= max_pal or letras + len(w["w"]) > max_letras or cur[-1]["w"][-1] in ",.!?;:"):
                pedacos.append(cur)
                cur = []
            cur.append(w)
        if cur:
            pedacos.append(cur)
        for i, pc in enumerate(pedacos):
            fim = pedacos[i + 1][0]["s"] if i + 1 < len(pedacos) else min(L["end"] + 0.35, prox - 0.03)
            out.append({"words": pc, "s": pc[0]["s"], "e": fim})
    return out


def _limpa(w):
    return w.replace("...", "").replace("*", "").strip()


# palavras que nunca ficam sozinhas no fim da linha: artigos, preposições, conjunções e números
GRUDA = set("""a o as os um uma uns umas e ou de do da dos das no na nos nas em ao à com por pra pro sem que se
sua seu suas seus minha meu minhas meus nossa nosso tua teu
the a an and or of to in on at for with by from my your his her our their is no not
el la los las un una y del al en con para por mi tu su le les des du et pour avec""".split())


def _gruda(w):
    p = w.lower().strip(".,!?:;\"'")
    return p in GRUDA or p.isdigit() or (len(p) == 1 and p.isalpha())


def quebra(pal, mede, larg_max, max_linhas=3):
    """Quebra um título em até 3 linhas por GRUPO DE SENTIDO ("3 GUYS. 1 LOCKED DOOR." vira
    "3 GUYS" / "1 LOCKED DOOR"). Cada jeito de quebrar ganha pontos contra: número, artigo ou
    preposição no fim da linha, cortar um grupo no meio quando a frase tem pontuação,
    precisar diminuir a letra, linha a mais, palavra curta sozinha e linhas desiguais."""
    from itertools import combinations
    n = len(pal)
    tem_pont = any(w[-1] in ".,!?:;" for w in pal[:-1])
    melhor = None
    for nl in range(1, min(max_linhas, n) + 1):
        for cortes in combinations(range(1, n), nl - 1):
            lim = (0,) + cortes + (n,)
            linhas = [pal[lim[i]:lim[i + 1]] for i in range(nl)]
            ws = [mede(" ".join(li)) for li in linhas]
            pena = 0.0
            for i, li in enumerate(linhas[:-1]):
                fecha_num = (li[-1].strip(".,!?:;").isdigit() and len(li) > 1
                             and li[-2][-1] not in ".,!?:;" and not _gruda(li[-2]))  # "SALMO 23" fecha o grupo
                if _gruda(li[-1]) and not fecha_num:
                    pena += 1000
                elif fecha_num and not _gruda(linhas[i + 1][0]):
                    pena += 400                      # "ORE 3 / VEZES": talvez o número fosse da palavra seguinte
                if tem_pont and li[-1][-1] not in ".,!?:;":
                    pena += 500
            for a, b in zip(linhas, linhas[1:]):
                if b[0].strip(".,!?:;").isdigit() and a[-1][-1] not in ".,!?:;":
                    pena += 800                      # número fica com a palavra de antes ("SALMO 23")
            pena += sum(500 for li in linhas for w in li[:-1] if w[-1] in ".!?:;")
            pena += max(0.0, max(ws) / larg_max - 1) * 500
            pena += (nl - 1) * 40
            pena += sum(300 for li in linhas if nl > 1 and len(li) == 1 and len(li[0].strip(".,!?:;")) <= 5)
            pena += (max(ws) - min(ws)) / larg_max * 60
            if melhor is None or pena < melhor[0]:
                melhor = (pena, [" ".join(li) for li in linhas])
    return melhor[1]


class Filme:
    def __init__(self, timeline=None):
        tl = json.load(open(timeline or os.path.join(RAIZ, "voz", "timeline.json"), encoding="utf-8"))
        self.falas = json.load(open(os.path.join(RAIZ, "falas.json"), encoding="utf-8"))
        self.cfg_cenas = json.load(open(os.path.join(RAIZ, "cenas.json"), encoding="utf-8"))
        self.r = Roteiro(tl, self.falas, self.cfg_cenas)
        self.blocos = blocos(tl)
        self.TE = self.r.TE
        self.DUR = self.TE + VOLTA
        f = self.falas.get("fonte") or "LilitaOne-Regular.ttf"
        self.arq_fonte = f if os.path.isabs(f) else next(
            (p for p in (os.path.join(RAIZ, f), os.path.join(AQUI, "fonts", f)) if os.path.exists(p)), f)
        cores = self.falas.get("cores", {})
        self.cor_destaque = hexa(cores["destaque"]) if "destaque" in cores else AMARELO
        self._img = {}
        self._luz = self._raios()
        self._vinheta = self._faz_vinheta()

    # ------------------------------------------------------------ imagens
    def imagem(self, cid):
        if cid not in self._img:
            pasta = os.path.join(RAIZ, "imagens")
            arq = next((os.path.join(pasta, cid + e) for e in (".png", ".jpg", ".jpeg", ".webp")
                        if os.path.exists(os.path.join(pasta, cid + e))), None)
            if not arq:
                raise SystemExit(f"Falta a imagem da cena {cid} em imagens/ (rode tools/imagens.py)")
            im = Image.open(arq).convert("RGB")
            k = max(W / im.width, H / im.height)           # cobre a tela inteira
            im = im.resize((math.ceil(im.width * k), math.ceil(im.height * k)), Image.LANCZOS)
            x0, y0 = (im.width - W) // 2, (im.height - H) // 2
            self._img[cid] = im.crop((x0, y0, x0 + W, y0 + H))
        return self._img[cid]

    def fundo(self, i, t):
        c = self.r.cenas[i]
        im = self.imagem(c["id"])
        dur = max(0.5, c["t1"] - c["t0"] + FUSAO)
        k = suave(clamp((t - c["t0"]) / dur))
        mov = c.get("mov", "zoom_in")
        fx, fy = c.get("foco", [0.5, 0.45])
        z, ox, oy = 1.0, 0.0, 0.0
        if mov == "zoom_in":
            z = lerp(1.02, 1.14, k)
        elif mov == "zoom_out":
            z = lerp(1.14, 1.02, k)
        elif mov in ("pan_dir", "pan_esq"):
            z = 1.12
            ox = lerp(-1, 1, k) * (1 if mov == "pan_dir" else -1)
        elif mov in ("sobe", "desce"):
            z = 1.12
            oy = lerp(1, -1, k) * (1 if mov == "sobe" else -1)
        w, h = W / z, H / z
        cx = clamp(fx * W + ox * (W - w) / 2, w / 2, W - w / 2)
        cy = clamp(fy * H + oy * (H - h) / 2, h / 2, H - h / 2)
        return im.resize((W, H), Image.BILINEAR, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))

    # ------------------------------------------------------------ luz
    def _raios(self):
        """Raios de sol vindo de cima (desenhados uma vez; no vídeo eles respiram)."""
        lay = Image.new("L", (W // 2, H // 2), 0)
        d = ImageDraw.Draw(lay)
        ox, oy = W // 4, -60
        rnd = np.random.default_rng(7)
        for _ in range(16):
            a = rnd.uniform(math.radians(55), math.radians(125))
            larg = rnd.uniform(0.02, 0.06)
            comp = 1400
            p1 = (ox + comp * math.cos(a - larg), oy + comp * math.sin(a - larg))
            p2 = (ox + comp * math.cos(a + larg), oy + comp * math.sin(a + larg))
            d.polygon([(ox, oy), p1, p2], fill=int(rnd.uniform(40, 90)))
        lay = lay.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BILINEAR)
        g = np.linspace(1.0, 0.0, H)[:, None] ** 1.6          # some descendo a tela
        return (np.asarray(lay, np.float32) / 255.0) * g

    def _faz_vinheta(self):
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
        return np.clip(1.0 - 0.45 * np.clip(r - 0.55, 0, 1) ** 1.5, 0.55, 1.0)[..., None].astype(np.float32)

    def luz(self, img, t, c):
        a = np.asarray(img, np.float32)
        forca = c.get("raios", 0.55)
        if forca:
            resp = 0.75 + 0.25 * math.sin(t * 1.3)
            cor = np.array(c.get("cor_luz", [255, 226, 160]), np.float32)
            a = a + (self._luz * forca * resp)[..., None] * cor * 0.55
        for tf in self.r.flares:                              # brilho atravessando
            k = (t - tf) / 0.7
            if 0 <= k <= 1:
                xs = lerp(-200, W + 200, suave(k))
                faixa = np.exp(-((np.arange(W) - xs) / 160.0) ** 2) * math.sin(math.pi * k) * 0.35
                a = a + faixa[None, :, None] * np.array([255, 235, 190], np.float32)
        a = a * self._vinheta
        out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        if c.get("particulas", True):                       # partículas de luz subindo
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for n in range(46):
                h1, h2 = _sorteio(n), _sorteio(n + 500)
                x = (h1 * W + 30 * math.sin(t * 0.7 + n)) % W
                y = (H - ((t * (30 + 50 * h2) + h2 * H) % (H + 80)))
                rr = 2 + 4 * h2
                al = int(120 + 100 * math.sin(t * 2 + n))
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 240, 200, max(0, al)))
            out = Image.alpha_composite(out.convert("RGBA"), lay.filter(ImageFilter.GaussianBlur(1.5))).convert("RGB")
        return out

    # ------------------------------------------------------------ texto
    def _texto(self, q, d, txt, x, y, tam, cor, contorno=None, ancora="mm"):
        f = fonte(tam, self.arq_fonte)
        sw = contorno if contorno is not None else max(3, int(tam * 0.11))
        d.text((x + 4, y + 6), txt, font=f, fill=(0, 0, 0, 140), anchor=ancora, stroke_width=sw, stroke_fill=(0, 0, 0, 140))
        d.text((x, y), txt, font=f, fill=cor, anchor=ancora, stroke_width=sw, stroke_fill=PRETO)
        b = d.textbbox((x, y), txt, font=f, anchor=ancora, stroke_width=sw)
        q.textos.append(b)
        return b

    def _cabe(self, d, partes, tam, larg_max):
        f = fonte(tam, self.arq_fonte)
        ws = [d.textlength(p, font=f) for p in partes]
        esp = d.textlength(" ", font=f)
        tot = sum(ws) + esp * (len(ws) - 1)
        return tot, ws, esp

    def titulo(self, q, d, t):
        cur = self.r.titulo(t)
        if not cur or t >= self.r.cta[0]:          # no final quem aparece é o cartão do AMÉM
            return
        t0, txt = cur
        # o primeiro quadro é a CAPA do vídeo: o primeiro título já aparece inteiro, sem animação,
        # maior, e quebrado em linhas por grupo de sentido (cada linha no maior tamanho que cabe)
        capa = t0 <= 0.05
        k = 1.0 if capa else back(clamp((t - t0) / 0.3))
        base = TIT_TAM * (1.3 if capa else 1.0)
        mede = lambda s: self._cabe(d, [s], base, TIT_MAX)[0] + 2 * max(3, int(base * 0.11))
        linhas = [li.rstrip(".") or li for li in quebra(txt.split(), mede, TIT_MAX, 3 if capa else 2)]
        tams = [min(base * 1.15, base * TIT_MAX / mede(li)) for li in linhas]
        y = TIT_Y
        for i, (li, tm) in enumerate(zip(linhas, tams)):
            if i:
                y += (tams[i - 1] + tm) * 0.56
            cor = self.cor_destaque if capa and len(linhas) > 1 and i == len(linhas) - 1 else BRANCO
            self._texto(q, d, li, CENTRO_X, y, tm * max(0.05, k), cor)
        self._tit_baixo = y + tams[-1] * 0.6

    def legenda(self, q, d, t):
        b = next((c for c in self.blocos if c["s"] <= t < c["e"]), None)
        leg_y = max(LEG_Y, getattr(self, "_tit_baixo", 0) + LEG_TAM * 0.8)   # nunca em cima do título
        if not b:
            return
        pal = [(_limpa(w["w"]), w) for w in b["words"]]
        pal = [(p, w) for p, w in pal if p]
        if not pal:
            return
        # o contorno engorda cada palavra pros dois lados: o espaço entre elas conta o contorno
        def mede(ps, tam):
            _, ws, esp = self._cabe(d, [p for p, _ in ps], tam, LEG_MAX)
            sw = max(3, int(tam * 0.11))
            ws = [w + 2 * sw for w in ws]
            esp = esp * 1.1
            return sum(ws) + esp * (len(ws) - 1), ws, esp
        # cabe numa linha? senão diminui, mas nunca abaixo de LEG_MIN: passou disso, vai em 2 linhas
        tam = LEG_TAM
        tot = mede(pal, tam)[0]
        if tot > LEG_MAX:
            tam *= LEG_MAX / tot
        linhas = [pal]
        if tam < LEG_MIN and len(pal) > 1:
            tam = LEG_TAM
            corte = min(range(1, len(pal)), key=lambda i: max(mede(pal[:i], tam)[0], mede(pal[i:], tam)[0]))
            linhas = [pal[:corte], pal[corte:]]
            maior = max(mede(li, tam)[0] for li in linhas)
            if maior > LEG_MAX:
                tam *= LEG_MAX / maior
        tam = max(tam, min(LEG_MIN, LEG_TAM))
        q.leg_tam.append(tam)
        entra = back(clamp((t - b["s"]) / 0.18))
        atual = max((i for i, (_, w) in enumerate(pal) if w["s"] - 0.03 <= t), default=0)
        n = 0
        # deitado a legenda fica embaixo: a segunda linha sobe em vez de descer
        y0 = leg_y - (len(linhas) - 1) * tam * 1.12 if FORMATO == "horizontal" else leg_y
        for j, ps in enumerate(linhas):
            tot, ws, esp = mede(ps, tam)
            x = CENTRO_X - tot / 2
            y = y0 + j * tam * 1.12
            for (p, w), lw in zip(ps, ws):
                cor = self.cor_destaque if n == atual else BRANCO      # só a palavra falada fica amarela
                self._texto(q, d, p, x + lw / 2, y + 30 * (1 - entra), tam, cor)
                x += lw + esp
                n += 1

    def final(self, q, img, t):
        t0, palavra = self.r.cta
        ts, siga, canal = self.r.siga
        if t < t0:
            return img
        d = ImageDraw.Draw(img, "RGBA")
        if t < ts + 0.15:                                   # cartão da palavra do comentário
            k = back(clamp((t - t0) / 0.35))
            brilho = Image.new("L", (W, H), 0)
            ImageDraw.Draw(brilho).ellipse((CENTRO_X - 330, CTA_Y - 20 - 200, CENTRO_X + 330, CTA_Y - 20 + 200), fill=int(150 * clamp((t - t0) / 0.4)))
            brilho = brilho.filter(ImageFilter.GaussianBlur(60))
            img = Image.composite(Image.new("RGB", (W, H), (255, 236, 170)), img, brilho)
            d = ImageDraw.Draw(img, "RGBA")
            self._texto(q, d, palavra, CENTRO_X, CTA_Y, CTA_TAM * max(0.05, k), self.cor_destaque)
        else:                                               # "siga" no fim
            k = back(clamp((t - ts) / 0.35))
            linhas = [x for x in (siga, canal) if x]
            if linhas:
                f = fonte(80, self.arq_fonte)
                larg = max(d.textlength(x, font=f) for x in linhas) + 120
                alt = 120 * len(linhas) + 60
                larg, alt = min(SIGA_MAX, larg) * k, alt * k
                d.rounded_rectangle((CENTRO_X - larg / 2, SIGA_Y - alt / 2, CENTRO_X + larg / 2, SIGA_Y + alt / 2), 40,
                                    fill=(0, 0, 0, 150))
                for i, x in enumerate(linhas):
                    y = SIGA_Y + (i - (len(linhas) - 1) / 2) * 120
                    tam = 80 * max(0.05, k)
                    tot, _, _ = self._cabe(d, [x], tam, SIGA_MAX - 80)
                    if tot > SIGA_MAX - 80:
                        tam *= (SIGA_MAX - 80) / tot
                    self._texto(q, d, x, CENTRO_X, y, tam, self.cor_destaque if i == len(linhas) - 1 else BRANCO)
        return img

    # ------------------------------------------------------------ quadro
    def _monta(self, t):
        i = self.r.cena(t)
        c = self.r.cenas[i]
        img = self.fundo(i, t)
        if i + 1 < len(self.r.cenas) and t > c["t1"] - FUSAO:
            k = suave(clamp((t - (c["t1"] - FUSAO)) / FUSAO))
            img = Image.blend(img, self.fundo(i + 1, t), k)
        img = self.luz(img, t, c)
        q = Quadro(img)
        img = self.final(q, img, t)
        d = ImageDraw.Draw(img, "RGBA")
        self._tit_baixo = 0
        self.titulo(q, d, t)
        if t < self.r.siga[0]:
            self.legenda(q, d, t)
        q.img = img
        return q

    def seek(self, t):
        if t < self.TE:
            return self._monta(t)
        # volta pro começo: o último quadro funde no primeiro (loop)
        k = suave(clamp((t - self.TE) / (VOLTA - 0.04)))
        a, b = self._monta(self.TE - 0.01), self._monta(0.0)
        q = Quadro(Image.blend(a.img, b.img, k))
        q.textos = a.textos if k < 0.5 else b.textos
        q.leg_tam = a.leg_tam if k < 0.5 else b.leg_tam
        return q

    def quadro(self, t):
        return self.seek(t).final()


if __name__ == "__main__":
    import sys
    f = Filme()
    t = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    f.quadro(t).save(f"/tmp/q_{t:.2f}.png")
    print("ok", f.DUR)
