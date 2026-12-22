"""Gera a legenda do post: com Claude (se houver credencial) ou por modelo pronto."""
from __future__ import annotations

import os

from config import LOJA
from estoque import Veiculo

PROMPT_SISTEMA = f"""Você escreve legendas de Instagram para a {LOJA['nome']}, loja de seminovos e \
utilitários em Contagem/MG com mais de {LOJA['anos_mercado']} anos de mercado.

Regras:
- Português do Brasil, tom próximo e confiante, sem exageros nem promessas que não estão nos dados.
- Use SOMENTE as informações fornecidas sobre o veículo. Nunca invente opcionais, km, garantia ou condições.
- Estrutura: 1ª linha com modelo, ano e PREÇO (é a única que aparece no feed); 2ª linha com um gancho \
de uso e o WhatsApp {LOJA['whatsapp']}; provas de confiança do anúncio (abaixo da FIPE, único dono, IPVA \
pago...); 3 a 6 destaques em lista com emoji; financiamento/troca; chamada para o WhatsApp; endereço \
({LOJA['endereco']}).
- Se a descrição citar valor abaixo da FIPE ou repasse, pode destacar, mantendo os números exatos.
- Máximo de 900 caracteres antes das hashtags.
- Termine com 5 ou 6 hashtags: modelo, marca, categoria, #seminovosbh, #contagemmg, #deltaveiculos.
- Responda apenas com a legenda pronta, sem comentários."""


def _dados(v: Veiculo) -> str:
    return (
        f"Veículo: {v.marca} {v.modelo} {v.versao}\nAno: {v.ano}\nKm: {v.km}\n"
        f"Câmbio: {v.cambio}\nCombustível: {v.combustivel}\nCor: {v.cor}\n"
        f"Preço: {v.preco_fmt}\nCaracterísticas: {', '.join(v.caracteristicas) or '-'}\n"
        f"Opcionais: {', '.join(v.opcionais[:20]) or '-'}\n"
        f"Descrição do anúncio:\n{v.descricao[:1500] or '-'}"
    )


def legenda_ia(v: Veiculo) -> str:
    import anthropic

    client = anthropic.Anthropic()
    resp = client.beta.messages.create(
        model="claude-opus-5-5",
        max_tokens=4000,
        output_config={"effort": "low"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=PROMPT_SISTEMA,
        messages=[{"role": "user", "content": _dados(v)}],
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError("modelo recusou")
    texto = "".join(b.text for b in resp.content if b.type == "text").strip()
    if not texto:
        raise RuntimeError("resposta vazia")
    return texto


# ------------------------------------------------------------------ legenda padrão (sem IA)
# Estrutura baseada no que mais gera contato em anúncio de seminovo:
#  1. a 1ª linha é a única que aparece no feed antes do "mais": modelo, ano, PREÇO e um gancho de uso;
#  2. chamada para o WhatsApp logo no começo (e repetida no fim);
#  3. provas de confiança (abaixo da FIPE, único dono, IPVA pago...) antes da ficha técnica;
#  4. poucas hashtags (5-6), específicas e locais.

_PERFIS = {
    "caminhao": (["CARGO", "CONSTELLATION", "15.190", "8.160", "1718", "ACCELO", "L-1620", "LS-1634",
                  "G 380", "SCANIA", "ATEGO", "AXOR", "WORKER", "DELIVERY", "2P (DIESEL)"],
                 ["Caminhão pronto pra trabalhar e fazer dinheiro", "Pronto pra rodar e gerar renda"],
                 "#caminhoes"),
    "trator": (["AGRALE", "TRATOR"], ["Força pro campo e pro trabalho pesado"], "#maquinasagricolas"),
    "utilitario": (["HR", "DUCATO", "DAILY", "SPRINTER", "MASTER", "BONGO", "BAU", "BAÚ"],
                   ["Utilitário pronto pras suas entregas", "Mais carga, mais serviço, mais lucro"],
                   "#utilitarios"),
    "picape": (["S10", "STRADA", "TORO", "L200", "FRONTIER", "HILUX", "SAVEIRO", "OROCH", "RANGER",
                "AMAROK", "MONTANA", "PICK"],
               ["Força pro trabalho e conforto pro dia a dia", "Picape pronta pra qualquer serviço"],
               "#picape"),
    "suv": (["HR-V", "PAJERO", "DUSTER", "CRETA", "RENEGADE", "COMPASS", "ECOSPORT", "TRACKER", "KICKS"],
            ["Espaço, conforto e segurança pra família", "Pronto pra cidade e pra estrada"], "#suv"),
    "moto": (["CG ", "FAN", "BIZ", "TITAN", "FAZER", "FACTOR", "XRE", "POP"],
             ["Economia e agilidade no dia a dia"], "#motos"),
    "carro": ([], ["Econômico e pronto pro seu dia a dia", "Ótima opção pra sair de carro novo hoje"],
              "#carrosusados"),
}

# opcionais mais valorizados pelo comprador, nessa ordem
_OPC_PRIORIDADE = ["Tração 4x4", "Câmbio automático", "Ar condicionado", "Direção Elétrica", "Direção Hidraulica",
                   "Central multimídia", "Bancos de Couro", "Freios ABS", "Airbag motorista", "Controle de tração",
                   "Câmera de ré", "Sensor de estacionamento", "Rodas de liga leve", "Bluetooth", "GPS",
                   "Vidros elétricos", "Travas elétricas", "Alarme", "Farol de milha"]

_CONFIANCA = [  # (texto que aparece no anúncio, como mostrar)
    ("único dono", "Único dono"), ("unico dono", "Único dono"),
    ("ipva pago", "IPVA pago"), ("licenciado", "Licenciado"),
    ("sem leilão", "Sem leilão"), ("sem leilao", "Sem leilão"),
    ("sem sinistro", "Sem sinistro"), ("chave reserva", "Chave reserva"),
    ("revisad", "Revisado"), ("nota fiscal", "Manutenção com nota fiscal"),
    ("manual do proprietário", "Manual do proprietário"), ("laudo", "Laudo cautelar"),
]


_ORDEM = ["caminhao", "trator", "picape", "suv", "utilitario", "moto", "carro"]  # Oroch é picape; "HR-V" antes de "HR"


def _perfil(v: Veiculo) -> str:
    texto = f" {v.marca} {v.modelo} {v.versao} ".upper()
    for nome in _ORDEM:
        chaves = _PERFIS[nome][0]
        if any(k in texto for k in chaves):
            return nome
    return "carro"


def _tag(txt: str) -> str:
    return "#" + "".join(ch for ch in txt.lower() if ch.isalnum())


def _abaixo_fipe(v: Veiculo) -> str | None:
    """Só destaca a FIPE se o próprio anúncio disser (mantendo o número do anúncio)."""
    import re
    d = v.descricao.upper()
    m = re.search(r"R\$\s?([\d.]+(?:,\d{2})?)\s+ABAIXO DA (?:TABELA )?FIPE", d)
    if m:
        return f"R$ {m.group(1).split(',')[0]} abaixo da Tabela FIPE"
    m = re.search(r"(\d{1,2})\s?%\s+ABAIXO DA (?:TABELA )?FIPE", d)
    if m:
        return f"Quase {m.group(1)}% abaixo da Tabela FIPE" if "QUASE" in d[max(0, m.start() - 8):m.start()] \
            else f"{m.group(1)}% abaixo da Tabela FIPE"
    if "ABAIXO DA FIPE" in d or "ABAIXO DA TABELA FIPE" in d:
        return "Abaixo da Tabela FIPE"
    return None


def legenda_modelo(v: Veiculo) -> str:
    """Legenda sem IA, a partir de um modelo fixo, usando só os dados do anúncio."""
    perfil = _perfil(v)
    _, ganchos, tag_cat = _PERFIS[perfil]
    gancho = ganchos[int(v.id) % len(ganchos)] if v.id.isdigit() else ganchos[0]
    nome = f"{v.titulo} {v.ano}".strip()
    preco = f" por {v.preco_fmt}" if v.preco > 0 else ""

    # 1) primeira linha: o que aparece no feed
    linhas = [f"🚗 {nome}{preco}", f"{gancho}! 📲 WhatsApp {LOJA['whatsapp']}", ""]

    # 2) confiança
    provas = []
    fipe = _abaixo_fipe(v)
    if fipe:
        provas.append(f"💥 {fipe}")
    fonte = " ".join([*v.caracteristicas, v.descricao]).lower()
    vistos = set()
    for chave, rotulo in _CONFIANCA:
        if chave in fonte and rotulo not in vistos:
            vistos.add(rotulo)
            provas.append(f"✅ {rotulo}")
    if provas:
        linhas += provas[:5] + [""]

    # 3) ficha
    ficha = [f"📅 Ano {v.ano}"]
    if v.km and v.km != "N/I":
        ficha.append(f"🛣️ {v.km} km")
    if v.cambio:
        ficha.append(f"⚙️ Câmbio {v.cambio.lower()}")
    if v.combustivel:
        ficha.append(f"⛽ {v.combustivel}")
    if v.cor:
        ficha.append(f"🎨 {v.cor}")
    linhas += [f"📋 {v.titulo} {v.versao_fmt}".strip()] + ficha

    opc = [o for p in _OPC_PRIORIDADE for o in v.opcionais if o.lower() == p.lower()]
    opc += [o for o in v.opcionais if o not in opc]
    if opc:
        linhas.append("⭐ " + ", ".join(opc[:5]))

    # 4) oferta + chamada
    linhas += [
        "",
        (f"💰 {v.preco_fmt} | " if v.preco > 0 else "💰 ") + "Financiamos e aceitamos seu usado na troca.",
        f"👉 Chame no WhatsApp {LOJA['whatsapp']} e agende sua visita ou simule o financiamento sem compromisso.",
        f"📍 {LOJA['endereco']}",
        "",
    ]

    # 5) hashtags: poucas e certeiras
    tags = [_tag(v.modelo_fmt), _tag(v.marca_fmt), tag_cat, "#seminovosbh", "#contagemmg", "#deltaveiculos"]
    linhas.append(" ".join(dict.fromkeys(tags)))
    return "\n".join(linhas)


def tem_credencial_claude() -> bool:
    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        return True
    return os.path.exists(os.path.expanduser("~/.config/anthropic"))


def gerar_legenda(v: Veiculo) -> tuple[str, str]:
    """Retorna (legenda, origem) — origem é 'ia' ou 'modelo'."""
    if tem_credencial_claude():
        try:
            return legenda_ia(v), "ia"
        except Exception as e:
            print(f"  aviso: IA indisponível ({e}); usando legenda modelo")
    return legenda_modelo(v), "modelo"
