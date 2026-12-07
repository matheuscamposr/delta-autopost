"""Gera as artes dos posts (carrossel) no padrão visual da Delta."""
from __future__ import annotations

import io
import os
from functools import lru_cache
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from config import ARTE_ALTURA as H, ARTE_LARGURA as W, CORES as C, LOJA, USER_AGENT
from estoque import Veiculo

BASE = Path(__file__).parent
FONTES = BASE / "fontes"

_CANDIDATAS = {
    "black": ["Montserrat-Black.ttf", "Montserrat-ExtraBold.ttf",
              "/usr/share/fonts/opentype/montserrat/Montserrat-Black.otf",
              "/usr/share/fonts/truetype/montserrat/Montserrat-Black.ttf",
              "C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/ariblk.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "bold": ["Montserrat-Bold.ttf",
             "/usr/share/fonts/opentype/montserrat/Montserrat-Bold.otf",
             "/usr/share/fonts/truetype/montserrat/Montserrat-Bold.ttf",
             "C:/Windows/Fonts/segoeuib.ttf",
             "C:/Windows/Fonts/arialbd.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "regular": ["Montserrat-Medium.ttf",
                "/usr/share/fonts/opentype/montserrat/Montserrat-Medium.otf",
                "/usr/share/fonts/truetype/montserrat/Montserrat-Medium.ttf",
                "C:/Windows/Fonts/segoeui.ttf",
                "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}


@lru_cache(maxsize=None)
def fonte(peso: str, tamanho: int) -> ImageFont.FreeTypeFont:
    for nome in _CANDIDATAS[peso]:
        p = FONTES / nome if not os.path.isabs(nome) and ":" not in nome else Path(nome)
        if p.exists():
            return ImageFont.truetype(str(p), tamanho)
    return ImageFont.load_default(tamanho)


def fonte_que_cabe(texto: str, peso: str, maximo: int, largura: int) -> ImageFont.FreeTypeFont:
    t = maximo
    while t > 20:
        f = fonte(peso, t)
        if f.getlength(texto) <= largura:
            return f
        t -= 2
    return fonte(peso, t)


@lru_cache(maxsize=256)
def baixar_imagem(url: str) -> Image.Image:
    r = requests.get(url, timeout=30, headers={"User-Agent": USER_AGENT})
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGBA")


def logo() -> Image.Image:
    cache = BASE / "assets" / "logo.png"
    if cache.exists():
        return Image.open(cache).convert("RGBA")
    img = baixar_imagem(LOJA["logo_url"])
    cache.parent.mkdir(exist_ok=True)
    img.save(cache)
    return img


def logo_altura(h: int) -> Image.Image:
    lg = logo()
    bbox = lg.getbbox()
    if bbox:
        lg = lg.crop(bbox)
    return lg.resize((int(lg.width * h / lg.height), h), Image.LANCZOS)


def cantos_arredondados(img: Image.Image, raio: int) -> Image.Image:
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, *img.size), raio, fill=255)
    out = img.convert("RGBA")
    out.putalpha(mask)
    return out


def _sombra(base: Image.Image, caixa: tuple[int, int, int, int], raio: int, deslocamento=14, blur=22):
    sombra = Image.new("RGBA", base.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = caixa
    ImageDraw.Draw(sombra).rounded_rectangle(
        (x0, y0 + deslocamento, x1, y1 + deslocamento), raio, fill=(10, 20, 50, 90))
    base.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(blur)))


def _pill(d: ImageDraw.ImageDraw, x: int, y: int, texto: str, f, fundo, cor, pad=(26, 12), direita=False):
    tw = f.getlength(texto)
    asc, desc = f.getmetrics()
    w, h = tw + pad[0] * 2, asc + desc + pad[1] * 2
    if direita:
        x = x - w
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=fundo)
    d.text((x + pad[0], y + pad[1]), texto, font=f, fill=cor)
    return w, h


def selo_destaque(v: Veiculo) -> str | None:
    txt = (v.descricao + " " + " ".join(v.caracteristicas)).upper()
    if "ABAIXO DA FIPE" in txt or "ABAIXO DA TABELA" in txt:
        return "ABAIXO DA FIPE"
    if "ÚNICO DONO" in txt or "UNICO DONO" in txt:
        return "ÚNICO DONO"
    if v.cambio.lower() in ("automático", "cvt"):
        return "AUTOMÁTICO"
    return None


# ---------------------------------------------------------------- slide 1
def capa(v: Veiculo, selo: str | None = None) -> Image.Image:
    img = Image.new("RGBA", (W, H), C["branco"])
    d = ImageDraw.Draw(img)

    # fundo azul claro atrás da foto
    d.rectangle((0, 0, W, 760), fill=C["cinza_claro"])

    # topo: logo + selo
    lg = logo_altura(86)
    img.alpha_composite(lg, (56, 48))
    selo = selo or selo_destaque(v)
    if selo:
        _pill(d, W - 56, 62, selo, fonte("black", 30), C["amarelo"], C["azul"], direita=True)

    # título
    f_marca = fonte("bold", 34)
    d.text((56, 170), v.marca.upper(), font=f_marca, fill=C["azul_medio"])
    modelo = v.modelo_fmt
    f_mod = fonte_que_cabe(modelo, "black", 104, W - 112)
    d.text((52, 208), modelo, font=f_mod, fill=C["azul"])
    y_vers = 208 + f_mod.getmetrics()[0] + 22
    versao = v.versao_fmt
    f_v = fonte_que_cabe(versao, "regular", 36, W - 112)
    d.text((56, y_vers), versao, font=f_v, fill=(90, 100, 120))

    # foto
    foto = baixar_imagem(v.fotos[0] if v.fotos else v.foto_capa)
    caixa = (48, 400, W - 48, 400 + 590)
    fw, fh = caixa[2] - caixa[0], caixa[3] - caixa[1]
    foto = ImageOps.fit(foto, (fw, fh), Image.LANCZOS, centering=(0.5, 0.55))
    _sombra(img, caixa, 32)
    img.alpha_composite(cantos_arredondados(foto, 32), caixa[:2])

    # ficha técnica
    km_ok = v.km and v.km != "N/I"
    specs = [("ANO", v.ano), ("KM", v.km) if km_ok else ("COR", v.cor or "-"),
             ("CÂMBIO", v.cambio), ("COMBUSTÍVEL", v.combustivel)]
    col = (W - 96) / 4
    f_lbl, f_val = fonte("bold", 22), fonte("black", 34)
    for i, (lbl, val) in enumerate(specs):
        x = 48 + i * col
        if i:
            d.line((x, 1018, x, 1088), fill=(210, 216, 228), width=2)
        cx = x + col / 2
        d.text((cx, 1022), lbl, font=f_lbl, fill=(120, 130, 150), anchor="ma")
        fv = fonte_que_cabe(val, "black", 34, int(col) - 20)
        d.text((cx, 1054), val, font=fv, fill=C["azul"], anchor="ma")

    # faixa de preço
    d.rectangle((0, 1120, W, H), fill=C["azul"])
    d.rectangle((0, H - 14, W, H), fill=C["amarelo"])
    d.text((56, 1146), "POR APENAS", font=fonte("bold", 28), fill=(190, 205, 235))
    f_preco = fonte_que_cabe(v.preco_fmt, "black", 112, 600)
    d.text((52, 1176), v.preco_fmt, font=f_preco, fill=C["amarelo"])

    d.text((W - 56, 1160), "Chame no WhatsApp", font=fonte("bold", 28), fill=C["branco"], anchor="ra")
    d.text((W - 56, 1200), LOJA["whatsapp"], font=fonte("black", 40), fill=C["branco"], anchor="ra")
    d.text((W - 56, 1262), "Financiamos · Aceitamos troca", font=fonte("regular", 24),
           fill=(190, 205, 235), anchor="ra")
    return img.convert("RGB")


# ---------------------------------------------------------------- slides de foto
def slide_foto(v: Veiculo, url: str, n: int, total: int) -> Image.Image:
    img = Image.new("RGBA", (W, H), C["azul"])
    foto = baixar_imagem(url)

    # fundo: a própria foto desfocada e escurecida
    fundo = ImageOps.fit(foto, (W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    img.alpha_composite(fundo)
    img.alpha_composite(Image.new("RGBA", (W, H), (*C["azul"], 200)))

    # foto inteira, sem cortar
    alvo_w = W - 80
    f = foto.copy()
    f.thumbnail((alvo_w, 900), Image.LANCZOS)
    x, y = (W - f.width) // 2, (H - f.height) // 2 + 20
    _sombra(img, (x, y, x + f.width, y + f.height), 24, blur=28)
    img.alpha_composite(cantos_arredondados(f, 24), (x, y))

    d = ImageDraw.Draw(img)
    titulo = f"{v.titulo} {v.ano.split('/')[-1]}"
    d.text((50, 60), titulo, font=fonte_que_cabe(titulo, "black", 54, W - 300), fill=C["branco"])
    d.text((50, 130), v.preco_fmt, font=fonte("black", 44), fill=C["amarelo"])
    _pill(d, W - 50, 66, f"{n}/{total}", fonte("bold", 28), C["azul_medio"], C["branco"], direita=True)

    # rodapé
    lg = logo_altura(56)
    caixa_logo = Image.new("RGBA", (lg.width + 40, lg.height + 24), (0, 0, 0, 0))
    ImageDraw.Draw(caixa_logo).rounded_rectangle((0, 0, *caixa_logo.size), 18, fill=C["branco"])
    caixa_logo.alpha_composite(lg, (20, 12))
    img.alpha_composite(caixa_logo, (50, H - 130))
    d.text((W - 50, H - 100), f"WhatsApp {LOJA['whatsapp']}", font=fonte("bold", 32),
           fill=C["branco"], anchor="ra")
    return img.convert("RGB")


# ---------------------------------------------------------------- slide final
def slide_cta(v: Veiculo) -> Image.Image:
    img = Image.new("RGBA", (W, H), C["azul"])
    d = ImageDraw.Draw(img)
    d.ellipse((W - 520, -260, W + 260, 520), fill=C["azul_medio"])
    d.rectangle((0, H - 18, W, H), fill=C["amarelo"])

    lg = logo_altura(110)
    caixa = Image.new("RGBA", (lg.width + 60, lg.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(caixa).rounded_rectangle((0, 0, *caixa.size), 26, fill=C["branco"])
    caixa.alpha_composite(lg, (30, 20))
    img.alpha_composite(caixa, (70, 90))

    d.text((70, 340), "Gostou desse", font=fonte("black", 84), fill=C["branco"])
    d.text((70, 440), f"{v.modelo_fmt}?", font=fonte_que_cabe(f"{v.modelo_fmt}?", "black", 110, W - 140),
           fill=C["amarelo"])

    itens = [
        "Financiamento facilitado",
        "Aceitamos seu usado na troca",
        "Veículos revisados e com procedência",
        f"Mais de {LOJA['anos_mercado']} anos no mercado",
    ]
    y = 640
    for it in itens:
        d.ellipse((70, y + 8, 100, y + 38), fill=C["amarelo"])
        d.line([(77, y + 23), (83, y + 30), (94, y + 16)], fill=C["azul"], width=5, joint="curve")
        d.text((122, y), it, font=fonte("bold", 38), fill=C["branco"])
        y += 70

    # botão whatsapp
    by = 980
    d.rounded_rectangle((70, by, W - 70, by + 130), 65, fill=C["amarelo"])
    d.text((W // 2, by + 65), f"WhatsApp {LOJA['whatsapp']}", font=fonte("black", 50),
           fill=C["azul"], anchor="mm")
    d.text((W // 2, by + 175), LOJA["endereco"], font=fonte("regular", 30),
           fill=(200, 212, 240), anchor="mm")
    d.text((W // 2, by + 220), "deltaveiculosbh.com.br", font=fonte("bold", 30),
           fill=C["branco"], anchor="mm")
    return img.convert("RGB")


def story(v: Veiculo, chamada: str = "NOVIDADE NO ESTOQUE") -> Image.Image:
    """Arte vertical 1080x1920 para Stories: a capa do post com chamada em cima."""
    SW, SH = 1080, 1920
    img = Image.new("RGBA", (SW, SH), C["azul"])
    d = ImageDraw.Draw(img)
    d.ellipse((-300, -300, 600, 500), fill=C["azul_medio"])
    _pill(d, SW // 2 - int(fonte("black", 44).getlength(chamada)) // 2 - 34, 150, chamada,
          fonte("black", 44), C["amarelo"], C["azul"], pad=(34, 16))
    c = capa(v).convert("RGBA").resize((920, 1150), Image.LANCZOS)
    _sombra(img, (80, 300, 1000, 1450), 36, blur=30)
    img.alpha_composite(cantos_arredondados(c, 36), (80, 300))
    d.text((SW // 2, 1560), "Chame no WhatsApp", font=fonte("bold", 44),
           fill=C["branco"], anchor="mm")
    d.text((SW // 2, 1630), LOJA["whatsapp"], font=fonte("black", 64), fill=C["amarelo"], anchor="mm")
    return img.convert("RGB")


def gerar_carrossel(v: Veiculo, pasta: Path, max_fotos: int = 6, selo: str | None = None) -> list[Path]:
    """Capa + até `max_fotos` fotos + slide final. Retorna os arquivos JPG."""
    pasta.mkdir(parents=True, exist_ok=True)
    slides = [capa(v, selo)]
    fotos_extra = v.fotos[1:max_fotos + 1]
    total = len(fotos_extra) + 2
    for i, url in enumerate(fotos_extra, start=2):
        try:
            slides.append(slide_foto(v, url, i, total))
        except Exception as e:  # foto quebrada não derruba o post
            print(f"  aviso: foto ignorada ({e})")
    slides.append(slide_cta(v))
    arquivos = []
    for i, s in enumerate(slides, start=1):
        p = pasta / f"{i:02d}.jpg"
        s.save(p, "JPEG", quality=92, optimize=True)
        arquivos.append(p)
    return arquivos
