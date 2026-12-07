"""Artes de dicas (carrossel) e de datas comemorativas (post + story)."""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

from arte import _pill, fonte, logo_altura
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
TEMAS = {
    # tema: (fundo, destaque, cores dos confetes)
    "natal": ((120, 18, 30), C["amarelo"], [(255, 255, 255), (255, 196, 0), (40, 140, 70)]),
    "black-friday": ((12, 12, 14), C["amarelo"], [(255, 196, 0), (90, 90, 90)]),
    "_padrao": (C["azul"], C["amarelo"], [(255, 196, 0), (255, 255, 255), (24, 72, 170)]),
}


def arte_data(data: dict, tamanho=(W, H)) -> Image.Image:
    w, h = tamanho
    fundo, destaque, confetes = TEMAS.get(data["tema"], TEMAS["_padrao"])
    img = Image.new("RGBA", (w, h), fundo)
    d = ImageDraw.Draw(img)
    claro = tuple(min(255, c + 22) for c in fundo)
    d.ellipse((-w * 0.35, h * 0.62, w * 0.55, h * 1.25), fill=claro)
    d.ellipse((w * 0.6, -h * 0.18, w * 1.3, h * 0.3), fill=claro)

    livres = [  # áreas sem confete: logo, textos e rodapé
        (w * 0.3, h * 0.09, w * 0.7, h * 0.12 + 170),
        (40, h * 0.3, w - 40, h * 0.75),
        (w * 0.2, h * 0.84, w * 0.8, h * 0.95),
    ]
    rnd = random.Random(data["id"])
    for _ in range(90):  # confetes e estrelas
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        if any(x0 - 30 < x < x1 + 30 and y0 - 30 < y < y1 + 30 for x0, y0, x1, y1 in livres):
            continue
        r = rnd.randint(5, 16)
        cor = rnd.choice(confetes)
        if rnd.random() < 0.5:
            d.ellipse((x - r, y - r, x + r, y + r), fill=cor)
        else:
            pts = []
            for k in range(10):
                a = math.radians(k * 36 - 90)
                rr = r * 1.6 if k % 2 == 0 else r * 0.7
                pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
            d.polygon(pts, fill=cor)

    lg = _logo_caixa(90, (28, 18))
    img.alpha_composite(lg, ((w - lg.width) // 2, int(h * 0.12)))

    y = texto_bloco(d, (w // 2, int(h * 0.36)), data["titulo"], "black", 120, w - 140, destaque,
                    max_linhas=3, centro=True)
    d.rectangle((w // 2 - 60, y + 30, w // 2 + 60, y + 40), fill=C["branco"])
    texto_bloco(d, (w // 2, y + 80), data["mensagem"], "bold", 52, w - 180, C["branco"],
                max_linhas=4, entre=1.3, centro=True)

    d.text((w // 2, h - int(h * 0.12)), f"Equipe {LOJA['nome']}", font=fonte("bold", 40),
           fill=C["branco"], anchor="mm")
    d.text((w // 2, h - int(h * 0.12) + 56), LOJA["instagram"], font=fonte("regular", 32),
           fill=destaque, anchor="mm")
    return img.convert("RGB")


def gerar_data(data: dict, pasta: Path) -> tuple[Path, Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    post, story = pasta / "01.jpg", pasta / "story.jpg"
    arte_data(data).save(post, "JPEG", quality=92, optimize=True)
    arte_data(data, (1080, 1920)).save(story, "JPEG", quality=92, optimize=True)
    return post, story
