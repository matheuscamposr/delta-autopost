"""Confere o cadastro do carro antes de postar (erros de digitação e dados faltando no site).

Carro com problema fica retido: o robô posta outro no lugar e avisa por uma Issue no GitHub.
Corrigido no site, ele volta sozinho. Se o dado estranho estiver certo mesmo (ex.: carro antigo
com km muito baixo), coloque o ID do carro em liberados.json para o robô aceitar.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from estoque import Veiculo
from legenda import _perfil

BASE = Path(__file__).parent
LIBERADOS = BASE / "liberados.json"

# tipo: (km máximo, km máximo por ano de uso, km mínimo por ano de uso, preço mínimo)
LIMITES = {
    "caminhao":   (2_000_000, 250_000, 1_000, 25_000),
    "trator":     (2_000_000, 250_000, 0, 15_000),
    "utilitario": (1_200_000, 150_000, 1_000, 10_000),
    "picape":     (700_000, 80_000, 1_000, 8_000),
    "suv":        (600_000, 60_000, 1_000, 8_000),
    "carro":      (600_000, 60_000, 1_000, 5_000),
    "moto":       (300_000, 40_000, 200, 2_000),
}
ANOS_KM_BAIXO = 4      # só desconfia de km baixo em veículo com pelo menos esses anos de uso
QUEDA_SUSPEITA = 0.40  # preço caiu mais que isso desde o último post: provável erro de digitação


def _num(n: float) -> str:
    return f"{n:,.0f}".replace(",", ".")


def km_numero(txt: str) -> int | None:
    t = txt.strip()
    return int(t.replace(".", "")) if re.fullmatch(r"\d+(\.\d{3})*", t) else None


def problemas(v: Veiculo, hoje: date, postados: dict | None = None) -> list[str]:
    """Lista o que está errado ou suspeito no cadastro (vazia = pode postar)."""
    out = []
    km_max, km_ano_max, km_ano_min, preco_min = LIMITES[_perfil(v)]

    faltando = [nome for nome, valor in (("marca", v.marca), ("modelo", v.modelo), ("câmbio", v.cambio),
                                         ("combustível", v.combustivel))
                if valor.strip().upper() in ("", "N/I", "-")]
    if faltando:
        out.append(f"falta preencher: {', '.join(faltando)}")

    fab = None
    m = re.fullmatch(r"(\d{4})(?:/(\d{4}))?", v.ano.replace(" ", ""))
    if not m:
        out.append(f"ano faltando ou inválido ('{v.ano or 'vazio'}')")
    else:
        fab, mod = int(m[1]), int(m[2] or m[1])
        if not (1950 <= fab <= hoje.year and 0 <= mod - fab <= 1):
            out.append(f"ano estranho: {v.ano}")
            fab = None

    km = km_numero(v.km)
    if km is None or km == 0:
        out.append("km não informado" if v.km.strip().upper() in ("", "N/I", "0") else f"km inválido ('{v.km}')")
    else:
        anos = hoje.year - fab + 1 if fab else None
        if km > km_max or (anos and km > km_ano_max * anos):
            out.append(f"km alto demais para o ano: {_num(km)} km ({v.ano})")
        elif anos and anos >= ANOS_KM_BAIXO and km < km_ano_min * anos:
            out.append(f"km baixo demais para o ano: {_num(km)} km ({v.ano})")

    if v.preco <= 0:
        out.append("sem preço")
    elif v.preco < preco_min:
        out.append(f"preço baixo demais: {v.preco_fmt}")
    else:
        antes = (postados or {}).get(v.id, {}).get("preco") or 0
        if antes and v.preco < antes * (1 - QUEDA_SUSPEITA):
            out.append(f"preço caiu de R$ {_num(antes)} para {v.preco_fmt}: confirmar se é isso mesmo")
    return out


def liberados() -> set[str]:
    if not LIBERADOS.exists():
        return set()
    try:
        return {str(x) for x in json.loads(LIBERADOS.read_text(encoding="utf-8-sig"))}
    except (ValueError, TypeError) as e:  # arquivo editado errado não pode parar o robô
        print(f"aviso: liberados.json com erro, ignorado ({e})")
        return set()


def conferir(estoque: list[Veiculo], estado: dict, hoje: date) -> dict[str, list[str]]:
    """{id do carro: problemas} dos carros que não podem ser postados agora."""
    ok = liberados()
    achados = {v.id: problemas(v, hoje, estado["postados"]) for v in estoque if v.id not in ok}
    return {vid: p for vid, p in achados.items() if p}


def texto_aviso(estoque: list[Veiculo], retidos: dict[str, list[str]], estado: dict) -> str | None:
    """Texto do aviso só com o que é novo; guarda o que já foi avisado para não repetir todo dia."""
    atual = {}
    for v in estoque:
        itens = list(retidos.get(v.id, []))
        if not v.foto_ok:
            itens.append("sem foto no site")
        if itens:
            atual[v.id] = "; ".join(itens)
    avisados = estado.get("avisados", {})
    novos = [v for v in estoque if v.id in atual and avisados.get(v.id) != atual[v.id]]
    estado["avisados"] = atual
    if not novos:
        return None
    linhas = ["@matheuscamposr, o robô **não vai postar** estes veículos até o cadastro ser corrigido no site:", ""]
    linhas += [f"- **[{v.titulo} {v.ano}]({v.url})** (ID {v.id}): {atual[v.id]}" for v in novos]
    linhas += ["", "Depois de corrigido no site, o veículo volta sozinho para a fila. Enquanto isso, o robô posta outro.",
               "", "Se o dado estiver certo mesmo, coloque o ID do veículo em `liberados.json`, assim: `[\"1234567\"]`."]
    return "\n".join(linhas)
