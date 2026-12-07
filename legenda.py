"""Gera a legenda do post: com Claude (se houver credencial) ou por modelo pronto."""
from __future__ import annotations

import os

from config import HASHTAGS_BASE, LOJA
from estoque import Veiculo

PROMPT_SISTEMA = f"""Você escreve legendas de Instagram para a {LOJA['nome']}, loja de seminovos e \
utilitários em Contagem/MG com mais de {LOJA['anos_mercado']} anos de mercado.

Regras:
- Português do Brasil, tom próximo e confiante, sem exageros nem promessas que não estão nos dados.
- Use SOMENTE as informações fornecidas sobre o veículo. Nunca invente opcionais, km, garantia ou condições.
- Estrutura: 1 linha de gancho forte; 3 a 6 destaques em lista com emoji; preço; chamada para o \
WhatsApp {LOJA['whatsapp']}; endereço ({LOJA['endereco']}).
- Se a descrição citar valor abaixo da FIPE ou repasse, pode destacar, mantendo os números exatos.
- Máximo de 900 caracteres antes das hashtags.
- Termine com 8 a 12 hashtags: modelo, marca, categoria e cidade (BH, Contagem).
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


def legenda_modelo(v: Veiculo) -> str:
    """Legenda sem IA, a partir de um modelo fixo."""
    destaques = [f"📅 Ano {v.ano}", f"⚙️ Câmbio {v.cambio.lower()}", f"⛽ {v.combustivel}"]
    if v.km and v.km != "N/I":
        destaques.insert(1, f"🛣️ {v.km} km")
    for c in v.caracteristicas[:2]:
        destaques.append(f"✅ {c}")
    for o in v.opcionais[:3]:
        destaques.append(f"✔️ {o}")
    marca_tag = "#" + v.marca.lower().replace("-", "").replace(" ", "")
    modelo_tag = "#" + v.modelo.lower().replace("-", "").replace(" ", "")
    tags = " ".join([modelo_tag, marca_tag, *HASHTAGS_BASE])
    return (
        f"🚗 {v.titulo} {v.versao_fmt} esperando por você na Delta!\n\n"
        + "\n".join(destaques)
        + f"\n\n💰 Por {v.preco_fmt}\n"
        "🤝 Financiamos e aceitamos seu usado na troca.\n\n"
        f"📲 Chame no WhatsApp {LOJA['whatsapp']}\n"
        f"📍 {LOJA['endereco']}\n\n{tags}"
    )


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
