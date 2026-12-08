"""Artes de dicas (carrossel) e de datas comemorativas (post + story)."""
from __future__ import annotations

import math
import random
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from arte import _pill, fonte, fonte_que_cabe, logo_altura
from config import ARTE_ALTURA as H, ARTE_LARGURA as W, CORES as C, LOJA


def quebrar(texto: str, f, largura: int) -> list[str]:
    linhas, atual = [], ""
    for p in texto.split():
        teste = f"{atual} {p}".strip()
        if f.getlength(teste) <= largura:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def quebrar_equilibrado(texto: str, f, largura: int) -> list[str]:
    """Mesmo número de linhas que quebrar(), mas com linhas de tamanho parecido (sem 'viúva')."""
    linhas = quebrar(texto, f, largura)
    if len(linhas) < 2:
        return linhas
    melhor = linhas
    for larg in range(largura, int(largura * 0.4), -10):
        tentativa = quebrar(texto, f, larg)
        if len(tentativa) > len(linhas):
            break
        melhor = tentativa
    return melhor


def texto_bloco(d, xy, texto, peso, tam, largura, cor, max_linhas=6, entre=1.15, centro=False):
    """Escreve texto quebrado em linhas, reduzindo a fonte se passar de max_linhas."""
    while True:
        f = fonte(peso, tam)
        linhas = quebrar(texto, f, largura)
        if len(linhas) <= max_linhas or tam <= 24:
            break
        tam -= 4
    x, y = xy
    alt = int(tam * entre)
    for l in linhas:
        if centro:
            d.text((x, y), l, font=f, fill=cor, anchor="ma")
        else:
            d.text((x, y), l, font=f, fill=cor)
        y += alt
    return y


def _logo_caixa(h=60, pad=(22, 12)) -> Image.Image:
    lg = logo_altura(h)
    cx = Image.new("RGBA", (lg.width + pad[0] * 2, lg.height + pad[1] * 2), (0, 0, 0, 0))
    ImageDraw.Draw(cx).rounded_rectangle((0, 0, *cx.size), 18, fill=C["branco"])
    cx.alpha_composite(lg, pad)
    return cx


def _lampada(d, cx, cy, r):
    """Ícone simples de lâmpada (dica)."""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=C["amarelo"])
    d.rounded_rectangle((cx - r * 0.45, cy + r * 0.8, cx + r * 0.45, cy + r * 1.35), 8, fill=C["amarelo"])
    d.line((cx - r * 0.45, cy + r * 1.05, cx + r * 0.45, cy + r * 1.05), fill=C["azul"], width=6)
    for a in range(-150, -20, 32):  # raios
        rad = math.radians(a)
        d.line((cx + math.cos(rad) * r * 1.3, cy + math.sin(rad) * r * 1.3,
                cx + math.cos(rad) * r * 1.65, cy + math.sin(rad) * r * 1.65), fill=C["amarelo"], width=10)


# ---------------------------------------------------------------- DICAS
def dica_capa(dica: dict) -> Image.Image:
    img = Image.new("RGBA", (W, H), C["azul"])
    d = ImageDraw.Draw(img)
    d.ellipse((W - 560, H - 620, W + 300, H + 240), fill=C["azul_medio"])
    _lampada(d, W - 230, 300, 95)
    _pill(d, 70, 110, "DICA DELTA", fonte("black", 40), C["amarelo"], C["azul"], pad=(30, 14))
    texto_bloco(d, (70, 520), dica["titulo"], "black", 96, W - 140, C["branco"], max_linhas=4)
    d.text((70, H - 150), "Arraste para o lado  →", font=fonte("bold", 36), fill=C["amarelo"])
    lg = _logo_caixa(56)
    img.alpha_composite(lg, (W - lg.width - 60, H - 170))
    return img.convert("RGB")


def dica_item(dica: dict, n: int, total: int) -> Image.Image:
    titulo, texto = dica["itens"][n - 1]
    img = Image.new("RGBA", (W, H), C["branco"])
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 150), fill=C["azul"])
    d.text((70, 52), "DICA DELTA", font=fonte("black", 34), fill=C["amarelo"])
    d.text((W - 70, 58), f"{n}/{total}", font=fonte("bold", 30), fill=C["branco"], anchor="ra")

    # número grande
    d.ellipse((70, 260, 290, 480), fill=C["amarelo"])
    d.text((180, 370), f"{n:02d}", font=fonte("black", 100), fill=C["azul"], anchor="mm")

    y = texto_bloco(d, (70, 560), titulo, "black", 80, W - 140, C["azul"], max_linhas=3)
    d.rectangle((70, y + 30, 190, y + 40), fill=C["amarelo"])
    texto_bloco(d, (70, y + 80), texto, "regular", 50, W - 140, C["texto"], max_linhas=6, entre=1.35)

    d.rectangle((0, H - 130, W, H), fill=C["cinza_claro"])
    lg = logo_altura(60)
    img.alpha_composite(lg, (70, H - 95))
    d.text((W - 70, H - 82), f"WhatsApp {LOJA['whatsapp']}", font=fonte("bold", 32),
           fill=C["azul"], anchor="ra")
    return img.convert("RGB")


def cta_geral(titulo="Precisa de ajuda para escolher?") -> Image.Image:
    img = Image.new("RGBA", (W, H), C["azul"])
    d = ImageDraw.Draw(img)
    d.ellipse((W - 520, -260, W + 260, 520), fill=C["azul_medio"])
    d.rectangle((0, H - 18, W, H), fill=C["amarelo"])
    img.alpha_composite(_logo_caixa(110, (30, 20)), (70, 90))
    texto_bloco(d, (70, 360), titulo, "black", 92, W - 140, C["branco"], max_linhas=3)
    d.text((70, 720), "Fale com a nossa equipe:", font=fonte("bold", 42), fill=C["amarelo"])
    by = 820
    d.rounded_rectangle((70, by, W - 70, by + 130), 65, fill=C["amarelo"])
    d.text((W // 2, by + 65), f"WhatsApp {LOJA['whatsapp']}", font=fonte("black", 50),
           fill=C["azul"], anchor="mm")
    d.text((W // 2, by + 200), LOJA["endereco"], font=fonte("regular", 32), fill=(200, 212, 240), anchor="mm")
    d.text((W // 2, by + 250), "deltaveiculosbh.com.br", font=fonte("bold", 32), fill=C["branco"], anchor="mm")
    return img.convert("RGB")


def story_dica(dica: dict, chamada: str = "DICA RÁPIDA") -> Image.Image:
    """Story vertical (1080x1920) com a dica resumida em cartões numerados."""
    SW, SH = 1080, 1920
    img = _gradiente(SW, SH, (24, 72, 170), (8, 24, 70))
    lay = _camada(img)
    ImageDraw.Draw(lay).ellipse((SW - 520, -200, SW + 300, 560), fill=(255, 196, 0, 60))
    _colar_desfocado(img, lay, 60)
    d = ImageDraw.Draw(img)

    f_pill = fonte("black", 40)
    _pill(d, 70, 250, chamada, f_pill, C["amarelo"], C["azul"], pad=(30, 14))
    _lampada(d, SW - 190, 330, 70)
    y = texto_bloco(d, (70, 420), dica["titulo"], "black", 92, SW - 140, C["branco"], max_linhas=3,
                    entre=1.1)
    d.rectangle((70, y + 24, 190, y + 34), fill=C["amarelo"])
    y += 80

    f_t, f_x = fonte("bold", 44), fonte("regular", 32)
    limite = 1540
    for n, (titulo, texto) in enumerate(dica["itens"], start=1):
        linhas = quebrar(texto, f_x, SW - 140 - 170)[:2]
        alt = 70 + 44 * len(linhas) + 30
        if y + alt > limite:
            break
        lay = _camada(img)
        ImageDraw.Draw(lay).rounded_rectangle((70, y, SW - 70, y + alt), 30, fill=(255, 255, 255, 26),
                                              outline=(255, 255, 255, 60), width=2)
        img.alpha_composite(lay)
        d = ImageDraw.Draw(img)
        d.ellipse((100, y + 28, 170, y + 98), fill=C["amarelo"])
        d.text((135, y + 63), str(n), font=fonte("black", 40), fill=C["azul"], anchor="mm")
        d.text((200, y + 26), titulo, font=fonte_que_cabe(titulo, "bold", 44, SW - 300), fill=C["branco"])
        ty = y + 86
        for l in linhas:
            d.text((200, ty), l, font=f_x, fill=(205, 218, 245))
            ty += 44
        y += alt + 22

    d.text((SW // 2, 1610), "Dúvidas? Chame no WhatsApp", font=fonte("bold", 42), fill=C["branco"], anchor="mm")
    d.text((SW // 2, 1680), LOJA["whatsapp"], font=fonte("black", 60), fill=C["amarelo"], anchor="mm")
    lg = _logo_caixa(64)
    img.alpha_composite(lg, ((SW - lg.width) // 2, 1745))
    return img.convert("RGB")


def gerar_dica(dica: dict, pasta: Path) -> list[Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    total = len(dica["itens"])
    slides = [dica_capa(dica)] + [dica_item(dica, i, total) for i in range(1, total + 1)] + [cta_geral()]
    arquivos = []
    for i, s in enumerate(slides, start=1):
        p = pasta / f"{i:02d}.jpg"
        s.save(p, "JPEG", quality=92, optimize=True)
        arquivos.append(p)
    return arquivos


# ---------------------------------------------------------------- DATAS
OURO = (255, 205, 90)
BRANCO = (255, 255, 255)
MESES = ["JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO", "JULHO", "AGOSTO",
         "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"]

# tema: fundo (topo, base), destaque (ouro claro, ouro escuro), efeitos, cores dos efeitos
TEMAS = {
    "natal": dict(fundo=((150, 22, 38), (55, 6, 16)), ouro=((255, 236, 170), (226, 160, 40)),
                  efeitos=["bokeh", "enfeites", "neve", "brilhos"],
                  cores=[OURO, (245, 245, 245), (40, 150, 85), (230, 60, 70)]),
    "reveillon": dict(fundo=((22, 34, 84), (3, 6, 22)), ouro=((255, 238, 180), (220, 160, 50)),
                      efeitos=["fogos", "bokeh", "brilhos"], cores=[OURO, BRANCO, (130, 180, 255)]),
    "carnaval": dict(fundo=((110, 30, 160), (35, 10, 80)), ouro=((255, 240, 120), (255, 180, 0)),
                     efeitos=["serpentina", "confete", "brilhos"],
                     cores=[(255, 196, 0), (0, 200, 170), (255, 70, 140), (90, 200, 255), BRANCO]),
    "pascoa": dict(fundo=((140, 110, 200), (60, 40, 120)), ouro=((255, 245, 200), (255, 200, 90)),
                   efeitos=["bokeh", "brilhos"], cores=[(255, 230, 160), BRANCO, (200, 180, 255)]),
    "maes": dict(fundo=((200, 70, 120), (90, 20, 60)), ouro=((255, 240, 220), (255, 190, 140)),
                 efeitos=["bokeh", "coracoes", "brilhos"], cores=[(255, 200, 220), BRANCO, (255, 150, 180)]),
    "criancas": dict(fundo=((20, 160, 220), (15, 60, 150)), ouro=((255, 245, 150), (255, 190, 0)),
                     efeitos=["baloes", "confete", "brilhos"],
                     cores=[(255, 196, 0), (255, 80, 90), (60, 210, 120), (255, 140, 40), (190, 110, 255)]),
    "verde": dict(fundo=((10, 120, 70), (0, 45, 30)), ouro=((255, 240, 150), (255, 196, 0)),
                  efeitos=["bokeh", "brilhos"], cores=[(255, 220, 80), BRANCO, (60, 200, 120)]),
    "_padrao": dict(fundo=((30, 80, 190), (8, 24, 70)), ouro=((255, 236, 150), (255, 190, 0)),
                    efeitos=["bokeh", "brilhos"], cores=[(255, 210, 80), BRANCO, (120, 170, 255)]),
}
TEMAS["ano-novo"] = {**TEMAS["reveillon"], "numero": True}
TEMAS["independencia"] = TEMAS["tiradentes"] = TEMAS["verde"]
TEMAS["bh"] = TEMAS["contagem"] = {**TEMAS["_padrao"], "efeitos": ["bokeh", "cidade", "brilhos"]}


def _gradiente(w, h, c1, c2) -> Image.Image:
    col = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255
        col.putpixel((0, i), tuple(int(c1[k] + (c2[k] - c1[k]) * t) for k in range(3)))
    return col.resize((w, h), Image.BILINEAR).convert("RGBA")


def _camada(img):
    return Image.new("RGBA", img.size, (0, 0, 0, 0))


def _colar_desfocado(img, lay, raio):
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(raio)))


def _estrela4(d, x, y, r, cor):
    k = r * 0.22
    d.polygon([(x, y - r), (x + k, y - k), (x + r, y), (x + k, y + k), (x, y + r), (x - k, y + k),
               (x - r, y), (x - k, y - k)], fill=cor)


def _livre(x, y, zonas, folga=0):
    return not any(x0 - folga < x < x1 + folga and y0 - folga < y < y1 + folga for x0, y0, x1, y1 in zonas)


def _ef_bokeh(img, rnd, cores, zonas):
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    for _ in range(int(34 * h / 1350)):
        r = rnd.randint(int(w * 0.015), int(w * 0.075))
        x, y = rnd.randint(-20, w + 20), rnd.randint(-20, h + 20)
        c = rnd.choice(cores)
        a = rnd.randint(25, 70) if _livre(x, y, zonas) else rnd.randint(10, 28)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, a), outline=(*c, min(255, a + 50)), width=3)
    _colar_desfocado(img, lay, 5)


def _ef_brilhos(img, rnd, cores, zonas):
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    n = 0
    while n < int(40 * h / 1350):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        if not _livre(x, y, zonas, 20):
            continue
        n += 1
        r = rnd.randint(6, 22)
        c = rnd.choice([OURO, BRANCO])
        _estrela4(d, x, y, r, (*c, rnd.randint(160, 255)))
    _colar_desfocado(img, lay, 3)
    img.alpha_composite(lay)


def _ef_neve(img, rnd, cores, zonas):
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    for _ in range(int(160 * h / 1350)):
        x, y, r = rnd.randint(0, w), rnd.randint(0, h), rnd.choice([2, 2, 3, 4, 5])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(60, 170)))
    _colar_desfocado(img, lay, 1)


def _ef_enfeites(img, rnd, cores, zonas):
    """Bolas de Natal penduradas nas laterais do topo."""
    w, h = img.size
    sombra, lay = _camada(img), _camada(img)
    ds, d = ImageDraw.Draw(sombra), ImageDraw.Draw(lay)
    base = 1350 * 0.06
    for fx, fc, fr in [(0.07, 1.0, 0.060), (0.17, 2.2, 0.048), (0.27, 0.6, 0.040),
                       (0.73, 0.8, 0.042), (0.83, 2.5, 0.052), (0.93, 1.3, 0.062)]:
        x, comp, r = w * fx, base * fc + rnd.randint(0, 25), w * fr
        cy = comp + r * 1.25
        cor = rnd.choice([OURO, (235, 235, 240), (40, 150, 85), (230, 55, 70)])
        d.line((x, 0, x, comp), fill=(*OURO, 220), width=3)
        d.rounded_rectangle((x - r * 0.3, comp - 2, x + r * 0.3, comp + r * 0.32), 4, fill=(*OURO, 255))
        ds.ellipse((x - r + 8, cy - r + 14, x + r + 8, cy + r + 14), fill=(0, 0, 0, 110))
        # bola com volume: círculos concêntricos do escuro (borda) ao claro (reflexo no alto à esquerda)
        passos = 14
        for i in range(passos):
            t = i / (passos - 1)
            rr = r * (1 - 0.78 * t)
            ox, oy = -r * 0.32 * t, -r * 0.36 * t
            tom = tuple(int(min(255, c * (0.62 + 0.55 * t))) for c in cor)
            d.ellipse((x + ox - rr, cy + oy - rr, x + ox + rr, cy + oy + rr), fill=(*tom, 255))
        d.arc((x - r, cy - r * 0.22, x + r, cy + r * 0.22), 0, 180, fill=(*OURO, 230), width=4)
        d.ellipse((x - r * 0.52, cy - r * 0.62, x - r * 0.22, cy - r * 0.34), fill=(255, 255, 255, 190))
    _colar_desfocado(img, sombra, 10)
    img.alpha_composite(lay)


def _fogo(img, cx, cy, r, cor, rnd):
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    n = rnd.randint(22, 30)
    giro = rnd.random()
    for k in range(n):
        a = 2 * math.pi * (k + giro) / n
        ca, sa = math.cos(a), math.sin(a)
        for i in range(5):  # rastro que fica mais forte na ponta
            f0, f1 = 0.18 + i * 0.15, 0.18 + (i + 1) * 0.15
            d.line((cx + ca * r * f0, cy + sa * r * f0, cx + ca * r * f1, cy + sa * r * f1),
                   fill=(*cor, 50 + i * 45), width=3 + i // 2)
        pr = 5
        d.ellipse((cx + ca * r - pr, cy + sa * r - pr, cx + ca * r + pr, cy + sa * r + pr), fill=(*cor, 255))
        rr = r * 0.62  # anel interno
        a2 = a + math.pi / n
        d.ellipse((cx + math.cos(a2) * rr - 3, cy + math.sin(a2) * rr - 3,
                   cx + math.cos(a2) * rr + 3, cy + math.sin(a2) * rr + 3), fill=(255, 255, 255, 220))
    _colar_desfocado(img, lay, 9)
    img.alpha_composite(lay)


def _ef_fogos(img, rnd, cores, zonas):
    w, h = img.size
    pontos = [(0.16, 0.10, 0.17), (0.86, 0.08, 0.14), (0.88, 0.30, 0.10), (0.10, 0.33, 0.09),
              (0.12, 0.89, 0.11), (0.89, 0.88, 0.12)]
    for fx, fy, fr in pontos:
        _fogo(img, w * fx, h * fy, w * fr * rnd.uniform(0.9, 1.15), rnd.choice(cores), rnd)


def _ef_confete(img, rnd, cores, zonas):
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    n = 0
    while n < int(110 * h / 1350):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        if not _livre(x, y, zonas, 25):
            continue
        n += 1
        c = rnd.choice(cores)
        lw, lh, a = rnd.randint(8, 16), rnd.randint(16, 30), rnd.uniform(0, math.pi)
        pts = [(-lw / 2, -lh / 2), (lw / 2, -lh / 2), (lw / 2, lh / 2), (-lw / 2, lh / 2)]
        pts = [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)) for px, py in pts]
        d.polygon(pts, fill=(*c, 235))
    img.alpha_composite(lay)


def _ef_serpentina(img, rnd, cores, zonas):
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    for y0 in (h * 0.035, h * 0.17, h * 0.79):
        c = rnd.choice(cores)
        amp, freq, fase = rnd.randint(18, 40), rnd.uniform(2.5, 4.5), rnd.random() * 6
        pts = [(x, y0 + amp * math.sin(fase + freq * 2 * math.pi * x / w)) for x in range(-20, w + 21, 8)]
        d.line(pts, fill=(*c, 230), width=9, joint="curve")
    img.alpha_composite(lay)


def _ef_coracoes(img, rnd, cores, zonas):
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    n = 0
    while n < int(18 * h / 1350):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        if not _livre(x, y, zonas, 40):
            continue
        n += 1
        s = rnd.uniform(1.6, 4.2)
        pts = [(x + s * 16 * math.sin(t) ** 3,
                y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
               for t in [i * 2 * math.pi / 60 for i in range(60)]]
        d.polygon(pts, fill=(*rnd.choice(cores), rnd.randint(110, 200)))
    _colar_desfocado(img, lay, 1)
    img.alpha_composite(lay)


def _ef_baloes(img, rnd, cores, zonas):
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    for fx, fy, fr in [(0.09, 0.28, 0.065), (0.20, 0.20, 0.05), (0.88, 0.24, 0.068), (0.79, 0.16, 0.05),
                       (0.08, 0.84, 0.045), (0.92, 0.83, 0.05)]:
        x, y, r = w * fx, h * fy, w * fr
        c = rnd.choice(cores)
        cordao = [(x + math.sin(i / 3) * 8, y + r * 1.2 + i * 6) for i in range(int(h * 0.1 / 6))]
        d.line(cordao, fill=(255, 255, 255, 170), width=2)
        d.ellipse((x - r, y - r * 1.2, x + r, y + r * 1.2), fill=(*c, 245))
        d.polygon([(x - 9, y + r * 1.32), (x + 9, y + r * 1.32), (x, y + r * 1.16)], fill=(*c, 245))
        d.ellipse((x - r * 0.55, y - r * 0.85, x - r * 0.15, y - r * 0.3), fill=(255, 255, 255, 120))
    img.alpha_composite(lay)


def _ef_cidade(img, rnd, cores, zonas):
    """Silhueta de prédios na base, com janelas acesas."""
    w, h = img.size
    lay = _camada(img)
    d = ImageDraw.Draw(lay)
    x = -10
    while x < w:
        bw = rnd.randint(int(w * 0.05), int(w * 0.11))
        bh = rnd.randint(int(h * 0.07), int(h * 0.2))
        if abs(x + bw / 2 - w / 2) < w * 0.26:  # bem baixos no meio, onde fica o rodapé
            bh = int(h * 0.035)
        topo = h - bh
        d.rectangle((x, topo, x + bw, h), fill=(5, 12, 40, 205))
        if rnd.random() < 0.25:  # antena
            d.line((x + bw / 2, topo, x + bw / 2, topo - rnd.randint(20, 50)), fill=(5, 12, 40, 205), width=4)
        for jy in range(topo + 14, h - 10, 22):
            for jx in range(int(x) + 10, int(x + bw) - 10, 18):
                if rnd.random() < 0.35:
                    d.rectangle((jx, jy, jx + 7, jy + 10), fill=(255, 210, 110, rnd.randint(120, 230)))
        x += bw + rnd.randint(0, 8)
    img.alpha_composite(lay)


EFEITOS = {"cidade": _ef_cidade, "bokeh": _ef_bokeh, "brilhos": _ef_brilhos, "neve": _ef_neve, "enfeites": _ef_enfeites,
           "fogos": _ef_fogos, "confete": _ef_confete, "serpentina": _ef_serpentina,
           "coracoes": _ef_coracoes, "baloes": _ef_baloes}


def _texto_espacado(d, xy, texto, f, cor, espaco):
    larg = sum(f.getlength(ch) for ch in texto) + espaco * (len(texto) - 1)
    x, y = xy[0] - larg / 2, xy[1]
    for ch in texto:
        d.text((x, y), ch, font=f, fill=cor)
        x += f.getlength(ch) + espaco


def _texto_dourado(img, linhas, f, y0, alt, ouro):
    """Título com degradê dourado, sombra e brilho."""
    w = img.size[0]
    mask = Image.new("L", img.size, 0)
    dm = ImageDraw.Draw(mask)
    for i, l in enumerate(linhas):
        dm.text((w // 2, y0 + i * alt), l, font=f, fill=255, anchor="ma")
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sombra.putalpha(mask.point(lambda p: p * 0.55))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)), (0, 10))
    brilho = Image.new("RGBA", img.size, (*ouro[1], 0))
    brilho.putalpha(mask.point(lambda p: p * 0.6))
    img.alpha_composite(brilho.filter(ImageFilter.GaussianBlur(22)))
    bb = mask.getbbox() or (0, 0, w, 1)
    grad = _gradiente(w, max(1, bb[3] - bb[1]), ouro[0], ouro[1])
    cheio = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cheio.paste(grad, (0, bb[1]))
    cheio.putalpha(mask)
    img.alpha_composite(cheio)


def _numero_fundo(img, texto, cy, ouro):
    w = img.size[0]
    f = fonte("black", int(w * 0.40))
    lay = _camada(img)
    ImageDraw.Draw(lay).text((w // 2, cy), texto, font=f, fill=(0, 0, 0, 0), anchor="mm",
                             stroke_width=4, stroke_fill=(*ouro[1], 95))
    img.alpha_composite(lay)


def arte_data(data: dict, tamanho=(W, H)) -> Image.Image:
    w, h = tamanho
    t = TEMAS.get(data["tema"], TEMAS["_padrao"])
    ouro = t["ouro"]
    rnd = random.Random(data["id"] + str(h))
    img = _gradiente(w, h, *t["fundo"])

    # brilho atrás do texto
    lay = _camada(img)
    ImageDraw.Draw(lay).ellipse((-w * 0.1, h * 0.28, w * 1.1, h * 0.78), fill=(*t["fundo"][0], 255))
    ImageDraw.Draw(lay).ellipse((w * 0.15, h * 0.38, w * 0.85, h * 0.66), fill=(255, 255, 255, 40))
    _colar_desfocado(img, lay, 90)

    # medidas do bloco de texto (para os enfeites não ficarem em cima)
    f_tit = None
    for tam in range(int(w * 0.135), 60, -6):
        f_tit = fonte("black", tam)
        linhas = quebrar_equilibrado(data["titulo"], f_tit, w - 170)
        if (len(linhas) <= 2 and all(f_tit.getlength(l) <= w - 150 for l in linhas)) or tam <= 70:
            break
    alt_tit = int(f_tit.size * 1.08)
    f_msg = fonte("bold", int(w * 0.044))
    msg = quebrar_equilibrado(data["mensagem"], f_msg, w - 220)[:4]
    alt_msg = int(f_msg.size * 1.35)
    f_kick = fonte("bold", int(w * 0.03))
    bloco = 50 + 40 + len(linhas) * alt_tit + 50 + 30 + len(msg) * alt_msg
    y = int(h * 0.53 - bloco / 2)
    zonas = [(70, y - 20, w - 70, y + bloco + 20), (w * 0.3, h * 0.04, w * 0.7, h * 0.04 + 150),
             (w * 0.2, h * 0.88, w * 0.8, h)]

    if t.get("numero"):
        dia = date.fromisoformat(data["data"])
        ano = dia.year + 1 if data["tema"] == "reveillon" else dia.year
        _numero_fundo(img, str(ano), y + 50 + 40 + len(linhas) * alt_tit // 2, ouro)
    for ef in t["efeitos"]:
        EFEITOS[ef](img, rnd, t["cores"], zonas)

    # moldura fina
    lay = _camada(img)
    ImageDraw.Draw(lay).rounded_rectangle((28, 28, w - 28, h - 28), 26, outline=(*ouro[0], 120), width=3)
    img.alpha_composite(lay)

    story_ = h > 1600  # no story, a barra do Instagram cobre o topo
    lg = _logo_caixa(int(h * 0.055) if not story_ else 100, (26, 16))
    img.alpha_composite(lg, ((w - lg.width) // 2, int(h * (0.1 if story_ else 0.055))))

    d = ImageDraw.Draw(img)
    dia = date.fromisoformat(data["data"]) if data.get("data") else None
    if dia:
        _texto_espacado(d, (w // 2, y), f"{dia.day} DE {MESES[dia.month - 1]}", f_kick, (*ouro[0], 255), 7)
    y += 50 + 40
    _texto_dourado(img, linhas, f_tit, y, alt_tit, ouro)
    y += len(linhas) * alt_tit + 20
    d = ImageDraw.Draw(img)
    cx = w // 2  # divisor: linha ✦ linha
    d.line((cx - 150, y + 15, cx - 30, y + 15), fill=(*ouro[0], 230), width=3)
    d.line((cx + 30, y + 15, cx + 150, y + 15), fill=(*ouro[0], 230), width=3)
    _estrela4(d, cx, y + 15, 18, (*ouro[0], 255))
    y += 30 + 40
    for l in msg:
        d.text((cx, y), l, font=f_msg, fill=(255, 255, 255), anchor="ma")
        y += alt_msg

    rod = h - int(h * 0.085)
    _texto_espacado(d, (cx, rod - 30), f"EQUIPE {LOJA['nome'].upper()}", fonte("bold", int(w * 0.027)),
                    (255, 255, 255, 230), 6)
    d.text((cx, rod + 16), LOJA["instagram"], font=fonte("regular", int(w * 0.03)), fill=ouro[0], anchor="ma")
    return img.convert("RGB")


def gerar_data(data: dict, pasta: Path) -> tuple[Path, Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    post, story = pasta / "01.jpg", pasta / "story.jpg"
    arte_data(data).save(post, "JPEG", quality=92, optimize=True)
    arte_data(data, (1080, 1920)).save(story, "JPEG", quality=92, optimize=True)
    return post, story
