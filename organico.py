"""Conteúdo orgânico para engajar, intercalado com os carros (terça, quinta e sábado).

Formatos:
  duelo  dois carros do estoque: "qual você levaria?"          (automático, nunca acaba)
  preco  "quanto você acha que custa?", resposta no último slide (automático, nunca acaba)
  isso   isso ou aquilo (manual x automático...)               -> lista ISSO
  mito   mito ou verdade, em carrossel                         -> lista MITOS
  humor  listas para marcar os amigos                          -> lista HUMOR
  dica   as Dicas Delta de sempre (conteudo.py)

Para criar conteúdo novo: copie um bloco de ISSO, MITOS ou HUMOR e edite (o id não pode repetir).
"""
from __future__ import annotations

import random
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from config import ARTE_ALTURA as H, ARTE_LARGURA as W, CORES as C, LOJA
from conteudo import RODAPE

# dia da semana (0 = segunda): os dois formatos que se alternam, semana sim, semana não
SEMANA = {1: ("isso", "duelo"), 3: ("mito", "dica"), 5: ("preco", "humor")}
TAGS = "#carros #apaixonadosporcarros #seminovosbh #contagemmg #deltaveiculos"
DIAS_SEM_REPETIR_CARRO = 45

ISSO = [
    {"id": "cambio", "titulo": "Isso ou aquilo?", "a": "MANUAL", "b": "AUTOMÁTICO",
     "legenda": "Trocar marcha é um prazer ou um castigo no trânsito? 😅"},
    {"id": "ar", "titulo": "Na estrada, você vai de...", "a": "AR LIGADO", "b": "VIDRO ABERTO",
     "legenda": "Essa divide família em toda viagem! 😂"},
    {"id": "tipo", "titulo": "Na sua garagem, só cabe um", "a": "SUV", "b": "PICAPE",
     "legenda": "Garagem com uma vaga só: qual fica? 🤔"},
    {"id": "cor", "titulo": "Qual cor você escolhe?", "a": "PRETO", "b": "BRANCO",
     "legenda": "Um é lindo limpo, o outro esconde melhor a poeira. Qual é o seu? 👀"},
    {"id": "viagem", "titulo": "Viagem longa: sair que horas?", "a": "DE MADRUGADA", "b": "DEPOIS DO CAFÉ",
     "legenda": "Time que sai às 4h da manhã ou time que não abre mão do pão de queijo? ☕"},
    {"id": "carroceria", "titulo": "Isso ou aquilo?", "a": "HATCH", "b": "SEDÃ",
     "legenda": "Fácil de estacionar ou porta-malas gigante? 🧳"},
    {"id": "som", "titulo": "No som do carro toca...", "a": "SERTANEJO", "b": "ROCK",
     "legenda": "E se for outro estilo, conta qual! 🎶"},
    {"id": "vaga", "titulo": "Achou vaga. Como você entra?", "a": "DE FRENTE", "b": "DE RÉ",
     "legenda": "O jeito de estacionar diz muito sobre a pessoa. 😂"},
]

MITOS = [
    {"id": "economia", "titulo": "Descer na banguela economiza combustível?", "itens": [
        ("Descer na banguela economiza combustível", False,
         "Com a marcha engatada, a injeção eletrônica corta o combustível na descida. Na banguela, o motor "
         "continua gastando. E ainda é infração de trânsito."),
        ("Rodar sempre na reserva pode estragar a bomba", True,
         "O próprio combustível ajuda a refrigerar a bomba. Com o tanque sempre no fim, ela trabalha mais quente."),
        ("Tem que esquentar o motor parado antes de sair", False,
         "Nos carros com injeção eletrônica não precisa. Saia devagar nos primeiros minutos, sem forçar."),
    ], "legenda": "Você já caiu em algum desses? 😅"},
    {"id": "seminovo", "titulo": "Carro com km alto é sempre mau negócio?", "itens": [
        ("Carro com km alto é sempre mau negócio", False,
         "Manutenção em dia conta muito. Um carro mais rodado e bem cuidado pode estar melhor que um parado e "
         "sem revisão."),
        ("Você tem 30 dias para transferir o carro", True,
         "É o prazo do Código de Trânsito para passar o veículo para o seu nome. Perdeu o prazo, é multa e pontos."),
        ("Abaixo da FIPE, com certeza tem problema", False,
         "A FIPE é uma média. O preço muda com km, conservação e pressa de vender. Confira a procedência e "
         "aproveite."),
    ], "legenda": "Qual dessas você jurava que era diferente? 👀"},
    {"id": "combustivel", "titulo": "Gasolina aditivada deixa o carro mais forte?", "itens": [
        ("Gasolina aditivada deixa o carro mais forte", False,
         "Ela tem detergentes que ajudam a manter o motor limpo. O que muda na premium é a octanagem, e nem "
         "todo motor aproveita."),
        ("Etanol compensa até 70% do preço da gasolina", True,
         "É uma boa referência para a maioria dos carros flex. O ideal é medir o consumo do seu."),
        ("Pode completar o tanque depois do clique", False,
         "O excesso pode danificar o cânister, a peça que filtra os vapores do tanque. Parou no clique, está bom."),
    ], "legenda": "Manda pra quem sempre pede \"completa até a boca\"! ⛽"},
    {"id": "pneus", "titulo": "Pneu novo vai sempre na frente?", "itens": [
        ("Trocou só dois pneus? Os novos vão na frente", False,
         "Os fabricantes recomendam colocar os novos atrás. Isso ajuda a evitar que a traseira escape na chuva."),
        ("O certo é calibrar com o pneu frio", True,
         "Rodando, o ar esquenta e a pressão sobe. Calibre depois de rodar pouco, no posto mais perto de casa."),
        ("Estepe não precisa calibrar", False,
         "Ele perde pressão mesmo parado. Calibre junto com os outros para não passar aperto."),
    ], "legenda": "A primeira pega muita gente! Você sabia? 🛞"},
    {"id": "ar", "titulo": "Vidro aberto gasta menos que o ar?", "itens": [
        ("Na estrada, vidro aberto gasta menos que o ar", False,
         "Em velocidade alta, o vidro aberto aumenta a resistência do ar e pode gastar tanto quanto o ar ligado."),
        ("Ar-condicionado aumenta o consumo", True,
         "O compressor usa força do motor. Na cidade, em baixa velocidade, a diferença aparece mais."),
        ("No frio, não precisa ligar o ar", False,
         "Ligue por alguns minutos de vez em quando. Isso ajuda a manter o sistema lubrificado e conservado."),
    ], "legenda": "E aí, time ar ligado ou time vidro aberto? 🌬️"},
    {"id": "financiamento", "titulo": "Parcela menor é sempre o melhor negócio?", "itens": [
        ("Parcela menor é sempre o melhor negócio", False,
         "Parcela baixa com prazo longo pode sair bem mais cara no total. Compare o CET, o custo total."),
        ("Quitar antes dá desconto nos juros", True,
         "É direito do consumidor: ao antecipar parcelas, os juros caem proporcionalmente."),
        ("Só dá para dar entrada em dinheiro", False,
         "Seu carro usado pode entrar como entrada. Aqui na Delta a gente avalia o seu na troca."),
    ], "legenda": "Salva esse post para quando for trocar de carro! 📌"},
]

HUMOR = [
    {"id": "passageiros", "titulo": "Todo carro tem um desses passageiros",
     "itens": ["O DJ que não deixa a música acabar", "O que freia junto com você",
               "O que dorme em 5 minutos", "O que pergunta \"falta muito?\"", "O que come e enche tudo de farelo"],
     "chamada": "Marca quem é assim!", "legenda": "Qual deles é você? Seja sincero! 😂"},
    {"id": "mineiro", "titulo": "Mineiro no trânsito fala assim",
     "itens": ["\"Uai, o sinal abriu, sô!\"", "\"É logo ali\" (faltam 40 minutos)",
               "\"Nó, olha o trem que ele fez!\"", "\"Vira ali, ó\" (e não fala pra que lado)",
               "\"Cê vai por onde? Por lá é pior\""],
     "chamada": "Manda pra um mineiro!", "legenda": "Faltou alguma? Completa aí, uai! 🧀"},
    {"id": "murphy", "titulo": "As leis que todo motorista conhece",
     "itens": ["Lavou o carro? Vai chover", "Trocou de faixa? A outra começa a andar",
               "Está atrasado? Todo sinal fecha", "Achou vaga? É entrada de garagem",
               "Encheu o tanque? O preço baixou"],
     "chamada": "Manda pra quem lavou o carro hoje!", "legenda": "Qual acontece mais com você? 😂"},
    {"id": "apaixonado", "titulo": "Você ama seu carro se...",
     "itens": ["Olha pra trás depois de estacionar", "Para longe pra ninguém bater a porta",
               "Conversa com ele na subida", "Sente dor quando passa num buraco",
               "Deu nome pra ele"],
     "chamada": "Marca um apaixonado por carro!", "legenda": "Fez quantas dessas? E qual é o nome do seu? 👇"},
    {"id": "quem-nunca", "titulo": "Quem nunca?",
     "itens": ["Esqueceu onde estacionou", "Deu show cantando no sinal fechado",
               "Puxou a porta do carro errado", "Baixou o som pra achar o endereço",
               "Ligou o limpador em vez da seta"],
     "chamada": "Conta qual você já fez!", "legenda": "Quem disser que nunca fez nenhuma está mentindo! 😂"},
    {"id": "fases", "titulo": "As fases de quem quer trocar de carro",
     "itens": ["\"Vou só dar uma olhadinha\"", "Vê anúncio até na hora do almoço",
               "Já escolheu até a cor", "Convence a família com uma planilha",
               "\"Agora só falta escolher a vaga\""],
     "chamada": "Marca quem está nessa!", "legenda": "Em qual fase você está? 👀"},
]
_LISTAS = {"isso": ISSO, "mito": MITOS, "humor": HUMOR}
_TITULOS = {"duelo": "Duelo do estoque", "preco": "Quanto você acha que custa?"}


# ---------------------------------------------------------------- escolha
def formato_do_dia(dia: date) -> str | None:
    par = SEMANA.get(dia.weekday())
    return par[((dia.toordinal() - 1) // 7) % 2] if par else None


def proximo(formato: str, estado: dict) -> dict:
    """Próximo conteúdo do formato: o que foi usado menos vezes, na ordem da lista."""
    if formato in _TITULOS:
        return {"formato": formato, "id": formato, "titulo": _TITULOS[formato]}
    usados = [o["id"] for o in estado.get("organicos", []) if o["formato"] == formato]
    return {**min(_LISTAS[formato], key=lambda x: usados.count(x["id"])), "formato": formato}


def _candidatos(estoque, estado: dict, hoje: date, excluir: set) -> list:
    """Carros de passeio, SUVs e picapes que podem aparecer hoje, sem repetir os usados há pouco."""
    from agenda import PRECO_MAX, _dias
    from legenda import _perfil
    usados = {c for o in estado.get("organicos", []) if _dias(o["data"], hoje) < DIAS_SEM_REPETIR_CARRO
              for c in o.get("carros", [])}
    recentes = {i for i, p in estado["postados"].items() if _dias(p["data"], hoje) < 4}
    return sorted((v for v in estoque if 0 < v.preco <= PRECO_MAX and v.foto_ok
                   and v.id not in excluir | usados | recentes and _perfil(v) in ("carro", "suv", "picape")),
                  key=lambda v: v.id)


def escolher_duelo(estoque, estado: dict, hoje: date, excluir: set | None = None) -> tuple | None:
    """Dois carros do mesmo tipo, modelos diferentes e preço parecido (até 15% de diferença)."""
    from legenda import _perfil
    cs = _candidatos(estoque, estado, hoje, excluir or set())
    pares = [(a, b) for i, a in enumerate(cs) for b in cs[i + 1:]
             if _perfil(a) == _perfil(b) and a.modelo != b.modelo
             and abs(a.preco - b.preco) <= 0.15 * max(a.preco, b.preco)]
    return random.Random(f"duelo-{hoje}").choice(pares) if pares else None


def escolher_preco(estoque, estado: dict, hoje: date, excluir: set | None = None):
    """De preferência um carro que já teve o post dele, para não gastar um inédito."""
    cs = _candidatos(estoque, estado, hoje, excluir or set())
    pool = [v for v in cs if v.id in estado["postados"]] or cs
    return random.Random(f"preco-{hoje}").choice(pool) if pool else None


# ---------------------------------------------------------------- desenho
VERDE, VERMELHO = (22, 145, 84), (208, 44, 52)


def _caixa_texto(d, caixa, texto, peso, tam, cor, centro=True, entre=1.12, topo=False) -> int:
    """Escreve o texto no maior tamanho que cabe na caixa (largura e altura). Retorna o y final."""
    from arte import fonte
    from arte_conteudo import quebrar_equilibrado
    x0, y0, x1, y1 = caixa
    while True:
        f = fonte(peso, tam)
        linhas = quebrar_equilibrado(texto, f, x1 - x0)
        cabe = len(linhas) * tam * entre <= y1 - y0 and all(f.getlength(l) <= x1 - x0 for l in linhas)
        if cabe or tam <= 20:
            break
        tam -= 2
    alt = tam * entre
    y = y0 if topo else y0 + (y1 - y0 - alt * len(linhas)) / 2
    for i, l in enumerate(linhas):
        d.text(((x0 + x1) / 2 if centro else x0, y + alt * (i + 0.5)), l, font=f, fill=cor,
               anchor="mm" if centro else "lm")
    return int(y + alt * len(linhas))


def _texto_seta(d, x, y, texto, tam, cor, centro=False):
    """Frase com uma seta desenhada no fim (nem toda fonte tem o símbolo de seta)."""
    from arte import fonte_que_cabe
    f = fonte_que_cabe(texto, "bold", tam, W - 220)
    larg = f.getlength(texto)
    if centro:
        x = (W - larg - 80) / 2
    d.text((x, y), texto, font=f, fill=cor, anchor="lm")
    sx = x + larg + 24
    d.line((sx, y + 2, sx + 44, y + 2), fill=cor, width=7)
    d.polygon([(sx + 36, y - 16), (sx + 60, y + 2), (sx + 36, y + 20)], fill=cor)


def _marca(img, y=None, x=None):
    """Logo da loja em caixinha branca (centralizada na base, por padrão)."""
    from arte_conteudo import _logo_caixa
    lg = _logo_caixa(54)
    img.alpha_composite(lg, ((W - lg.width) // 2 if x is None else x, H - lg.height - 40 if y is None else y))


def _selo_centro(d, y, texto, fundo, cor, tam=38):
    from arte import _pill, fonte
    f = fonte("black", tam)
    _pill(d, int(W / 2 - f.getlength(texto) / 2 - 32), y, texto, f, fundo, cor, pad=(32, 14))


def _foto(url: str, tamanho) -> Image.Image:
    from arte import baixar_imagem
    return ImageOps.fit(baixar_imagem(url), tamanho, Image.LANCZOS, centering=(0.5, 0.55))


def _escurecer(img, y0, y1, forca=225):
    """Degradê azul-escuro de cima (transparente) para baixo, para o texto aparecer sobre a foto."""
    mask = Image.new("L", (1, 256))
    for i in range(256):
        mask.putpixel((0, i), int(forca * min(1, i / 150)))
    faixa = Image.new("RGBA", (W, y1 - y0), (6, 18, 56, 255))
    faixa.putalpha(mask.resize((W, y1 - y0)))
    img.alpha_composite(faixa, (0, y0))


def arte_isso(c: dict) -> list[Image.Image]:
    img = Image.new("RGBA", (W, H), C["azul"])
    d = ImageDraw.Draw(img)
    d.polygon([(0, 860), (W, 640), (W, H), (0, H)], fill=C["amarelo"])
    d.line([(0, 860), (W, 640)], fill=C["branco"], width=14)
    _caixa_texto(d, (80, 70, W - 80, 230), c["titulo"], "bold", 58, C["branco"])
    _caixa_texto(d, (70, 290, W - 70, 610), c["a"], "black", 170, C["amarelo"])
    _caixa_texto(d, (70, 880, W - 70, 1160), c["b"], "black", 170, C["azul"])
    d.ellipse((W / 2 - 92, 750 - 92, W / 2 + 92, 750 + 92), fill=C["branco"])
    _caixa_texto(d, (W // 2 - 80, 690, W // 2 + 80, 810), "OU", "black", 84, C["azul"])
    _marca(img)
    return [img]


def arte_humor(c: dict) -> list[Image.Image]:
    img = Image.new("RGBA", (W, H), C["amarelo"])
    d = ImageDraw.Draw(img)
    d.ellipse((W - 360, -260, W + 240, 340), fill=(255, 214, 64))
    _caixa_texto(d, (70, 70, W - 70, 330), c["titulo"], "black", 92, C["azul"], centro=False)
    y, alt = 370, 130
    for i, item in enumerate(c["itens"], start=1):
        d.rounded_rectangle((70, y, W - 70, y + alt - 18), 28, fill=C["branco"])
        d.ellipse((92, y + 18, 168, y + 94), fill=C["azul"])
        _caixa_texto(d, (92, y + 18, 168, y + 94), str(i), "black", 42, C["amarelo"])
        _caixa_texto(d, (196, y + 6, W - 96, y + alt - 24), item, "bold", 42, C["azul"], centro=False)
        y += alt
    d.rounded_rectangle((70, 1050, W - 70, 1160), 55, fill=C["azul"])
    _caixa_texto(d, (110, 1055, W - 110, 1155), c["chamada"], "black", 50, C["branco"])
    _marca(img)
    return [img]


def arte_mito(c: dict) -> list[Image.Image]:
    capa = Image.new("RGBA", (W, H), C["azul"])
    d = ImageDraw.Draw(capa)
    d.ellipse((-320, H - 640, 520, H + 200), fill=C["azul_medio"])
    d.rounded_rectangle((70, 110, 505, 230), 24, fill=VERMELHO)
    _caixa_texto(d, (90, 115, 485, 225), "MITO", "black", 76, C["branco"])
    d.rounded_rectangle((575, 110, W - 70, 230), 24, fill=VERDE)
    _caixa_texto(d, (595, 115, W - 90, 225), "VERDADE", "black", 76, C["branco"])
    _caixa_texto(d, (507, 115, 573, 225), "ou", "bold", 40, C["branco"])
    _caixa_texto(d, (70, 320, W - 70, 940), c["titulo"], "black", 118, C["branco"], centro=False)
    _texto_seta(d, 70, 1035, "Responda antes de arrastar", 46, C["amarelo"])
    _marca(capa, x=70)
    slides = [capa]
    for n, (frase, verdade, texto) in enumerate(c["itens"], start=1):
        cor = VERDE if verdade else VERMELHO
        img = Image.new("RGBA", (W, H), C["branco"])
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, W, 560), fill=C["cinza_claro"])
        _caixa_texto(d, (70, 50, W - 70, 120), f"{n} de {len(c['itens'])}", "bold", 36, (110, 120, 145))
        _caixa_texto(d, (80, 130, W - 80, 450), f"“{frase}”", "black", 74, C["azul"])
        d.rounded_rectangle((190, 480, W - 190, 640), 34, fill=cor)
        _caixa_texto(d, (220, 490, W - 220, 630), "VERDADE" if verdade else "MITO", "black", 100, C["branco"])
        _caixa_texto(d, (90, 690, W - 90, 1120), texto, "regular", 52, C["texto"], entre=1.32)
        d.rectangle((0, H - 16, W, H), fill=cor)
        _marca(img, y=H - 150)
        slides.append(img)
    return slides


def arte_duelo(a, b) -> list[Image.Image]:
    img = Image.new("RGBA", (W, H), C["azul"])
    topo, meio = 170, 735
    img.alpha_composite(_foto(a.foto_capa, (W, meio - topo)), (0, topo))
    img.alpha_composite(_foto(b.foto_capa, (W, H - meio)), (0, meio))
    _escurecer(img, meio - 300, meio)
    _escurecer(img, H - 250, H)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, topo), fill=C["azul"])
    _caixa_texto(d, (60, 20, W - 60, topo - 20), "QUAL VOCÊ LEVARIA?", "black", 84, C["branco"])
    d.rectangle((0, topo - 8, W, topo), fill=C["amarelo"])
    d.rectangle((0, meio - 5, W, meio + 5), fill=C["amarelo"])
    for v, letra, base in ((a, "A", meio - 82), (b, "B", H - 34)):
        d.ellipse((50, base - 128, 170, base - 8), fill=C["amarelo"])
        _caixa_texto(d, (50, base - 128, 170, base - 8), letra, "black", 78, C["azul"])
        _caixa_texto(d, (200, base - 132, W - 380, base - 62), v.modelo_fmt, "black", 56, C["branco"], centro=False)
        km = f"  ·  {v.km_fmt}" if v.km_fmt not in ("", "N/I") else ""
        _caixa_texto(d, (200, base - 58, W - 380, base - 8), f"{v.ano}{km}", "bold", 32, (215, 225, 245), centro=False)
        _caixa_texto(d, (W - 360, base - 120, W - 50, base - 16), v.preco_fmt, "black", 60, C["amarelo"])
    d.ellipse((W / 2 - 74, meio - 74, W / 2 + 74, meio + 74), fill=C["branco"], outline=C["amarelo"], width=8)
    _caixa_texto(d, (W // 2 - 60, meio - 50, W // 2 + 60, meio + 50), "VS", "black", 66, C["azul"])
    return [img]


def _slide_sem_preco(v, url) -> Image.Image:
    from arte import baixar_imagem, cantos_arredondados
    img = _foto(url, (W, H)).filter(ImageFilter.GaussianBlur(40))
    img.alpha_composite(Image.new("RGBA", (W, H), (*C["azul"], 190)))
    f = baixar_imagem(url).copy()
    f.thumbnail((W - 80, 900), Image.LANCZOS)
    img.alpha_composite(cantos_arredondados(f, 24), ((W - f.width) // 2, (H - f.height) // 2))
    d = ImageDraw.Draw(img)
    _caixa_texto(d, (60, 50, W - 60, 170), "E aí, já tem um palpite?", "black", 62, C["branco"])
    _texto_seta(d, 0, H - 105, "A resposta está no último slide", 42, C["amarelo"], centro=True)
    return img


def arte_preco(v) -> list[Image.Image]:
    from arte import capa
    img = Image.new("RGBA", (W, H), C["azul"])
    img.alpha_composite(_foto(v.fotos[0], (W, 720)), (0, 250))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 250), fill=C["amarelo"])
    _caixa_texto(d, (60, 25, W - 60, 225), "QUANTO VOCÊ ACHA QUE CUSTA?", "black", 88, C["azul"])
    _caixa_texto(d, (60, 990, W - 60, 1070), f"{v.titulo} {v.ano}", "black", 58, C["branco"])
    ficha = [v.km_fmt if v.km_fmt not in ("", "N/I") else v.cor, v.cambio, v.combustivel]
    _caixa_texto(d, (60, 1072, W - 60, 1130), "  ·  ".join(x for x in ficha if x), "bold", 38, (205, 218, 245))
    d.rounded_rectangle((190, 1150, W - 190, 1270), 60, fill=C["branco"])
    _caixa_texto(d, (220, 1155, W - 220, 1265), "R$ ??.???", "black", 78, C["azul"])
    _caixa_texto(d, (60, 1280, W - 60, 1335), "Comente seu palpite e arraste", "bold", 34, C["amarelo"])
    return [img] + [_slide_sem_preco(v, u) for u in v.fotos[1:4]] + [capa(v, "RESPOSTA")]


# ---------------------------------------------------------------- montar o post
def montar(c: dict, estoque, estado: dict, hoje: date, excluir: set | None = None):
    """Retorna (conteúdo, slides, legenda, ids dos carros usados)."""
    excluir = set(excluir or ())
    fmt = c["formato"]
    if fmt == "duelo":
        par = escolher_duelo(estoque, estado, hoje, excluir)
        if par:
            a, b = par
            leg = (f"🥊 Duelo do estoque: qual você levaria?\n\n🅰️ {a.titulo} {a.ano}, {a.preco_fmt}\n"
                   f"🅱️ {b.titulo} {b.ano}, {b.preco_fmt}\n\n👇 Comenta A ou B e diz o porquê!\n"
                   "📤 Manda pra aquele amigo que está em dúvida." + RODAPE)
            return c, arte_duelo(a, b), f"{leg}\n\n{TAGS}", [a.id, b.id]
    if fmt == "preco":
        from estoque import MIN_FOTOS, detalhar
        while v := escolher_preco(estoque, estado, hoje, excluir):
            v = detalhar(v)
            if len(v.fotos) >= MIN_FOTOS:
                leg = (f"🤔 Quanto você acha que custa esse {v.titulo} {v.ano}?\n\n"
                       "1️⃣ Comenta seu palpite (sem espiar!)\n2️⃣ Arrasta até o fim para ver a resposta\n"
                       "3️⃣ Volta e conta se chegou perto 😄" + RODAPE)
                return c, arte_preco(v), f"{leg}\n\n{TAGS}", [v.id]
            excluir.add(v.id)
    if fmt in _TITULOS:  # sem carro adequado hoje: vai um "isso ou aquilo" no lugar
        print(f"Sem carros para '{fmt}' hoje: posta um 'isso ou aquilo' no lugar.")
        c = proximo("isso", estado)
        fmt = "isso"
    if fmt == "isso":
        leg = f"{c['titulo']}\n\n👈 {c['a'].capitalize()} ou {c['b'].capitalize()}? 👉\n\n{c['legenda']}\n\n" \
              "👇 Vota aqui nos comentários!"
        slides = arte_isso(c)
    elif fmt == "mito":
        leg = f"🧐 Mito ou verdade? {c['titulo']}\n\nArrasta para descobrir!\n\n{c['legenda']}\n\n" \
              "📌 Salva para não esquecer e 📤 manda para quem ainda acredita nisso."
        slides = arte_mito(c)
    else:
        leg = f"😂 {c['titulo']}\n\n{c['legenda']}\n\n📤 {c['chamada']}"
        slides = arte_humor(c)
    return c, slides, f"{leg}\n\n🚗 {LOJA['nome']}, {LOJA['instagram']}\n\n{TAGS}", []


def salvar(slides: list[Image.Image], pasta: Path) -> list[Path]:
    pasta.mkdir(parents=True, exist_ok=True)
    arquivos = []
    for i, s in enumerate(slides, start=1):
        p = pasta / f"{i:02d}.jpg"
        s.convert("RGB").save(p, "JPEG", quality=92, optimize=True)
        arquivos.append(p)
    return arquivos
