"""Decide qual veículo postar hoje, sem repetir e priorizando novidades.

Ordem de prioridade:
  1. Veículo novo no estoque que ainda não foi postado  -> selo "NOVIDADE"
  2. Veículo já postado cujo preço baixou               -> selo "BAIXOU O PREÇO"
  3. Veículo nunca postado (estoque antigo)             -> selo automático
  4. Repostagem do que foi postado há mais tempo (mín. DIAS_REPOST dias)
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from estoque import Veiculo

ESTADO = Path(__file__).parent / "estado.json"
DIAS_REPOST = 30
PRECO_MAX = 200_000  # caminhões/ônibus acima disso ficam de fora dos posts automáticos


@dataclass
class Escolha:
    veiculo: Veiculo
    motivo: str          # novo | baixou | nunca_postado | repost
    selo: str | None
    chamada_story: str


# ---------------------------------------------------------------- calendário
# 0=segunda ... 6=domingo
# Carros são a prioridade. Dica é secundária: só numa quarta-feira a cada 15 dias
# (semanas pares do ano) ou quando não houver carro para postar.
DIA_DICA = 2           # quarta-feira
DIAS_DESCANSO = {6}    # domingo: só posta se for data comemorativa


def dia_de_dica(dia: date) -> bool:
    return dia.weekday() == DIA_DICA and dia.isocalendar()[1] % 2 == 0


def tipo_do_dia(estado: dict, hoje: date | None = None) -> tuple[str, dict | None]:
    """Retorna ('festa', data) | ('dica', dica) | ('veiculo', None) | ('nada', None)."""
    import conteudo
    hoje = hoje or date.today()
    festa = conteudo.data_festiva(hoje)
    if festa and festa["id"] not in estado["festas"]:
        return "festa", festa
    if hoje.weekday() in DIAS_DESCANSO:
        return "nada", None
    if dia_de_dica(hoje):
        return "dica", proxima_dica(estado)
    return "veiculo", None


def proxima_dica(estado: dict) -> dict:
    import conteudo
    feitas = estado["dicas"]
    # recomeça o rodízio quando todas já foram postadas
    ciclo = feitas[len(feitas) - len(feitas) % len(conteudo.DICAS):] if feitas else []
    for dica in conteudo.DICAS:
        if dica["id"] not in ciclo:
            return dica
    return conteudo.DICAS[0]


def registrar_conteudo(tipo: str, item_id: str, estado: dict, post_id: str, hoje: date | None = None) -> None:
    hoje = (hoje or date.today()).isoformat()
    estado["festas" if tipo == "festa" else "dicas"].append(item_id)
    estado["historico"].append({"data": hoje, "tipo": tipo, "id": item_id, "post_id": post_id})
    estado["historico"] = estado["historico"][-400:]


def carregar_estado() -> dict:
    estado = {}
    if ESTADO.exists():
        estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    for k, v in {"postados": {}, "vistos": {}, "historico": [], "dicas": [], "festas": []}.items():
        estado.setdefault(k, v)
    return estado


def salvar_estado(estado: dict) -> None:
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")


def _dias(iso: str, hoje: date) -> int:
    return (hoje - datetime.fromisoformat(iso).date()).days


def escolher(estoque: list[Veiculo], estado: dict, hoje: date | None = None) -> Escolha | None:
    hoje = hoje or date.today()
    postados, vistos = estado["postados"], estado["vistos"]
    primeira_execucao = not vistos
    elegiveis = [v for v in estoque if 0 < v.preco <= PRECO_MAX and v.foto_capa]

    # 1. novidades (aparecem no estoque depois que o robô começou a rodar)
    if not primeira_execucao:
        novos = [v for v in elegiveis if v.id not in vistos and v.id not in postados]
        if novos:
            v = max(novos, key=lambda v: int(v.id) if v.id.isdigit() else 0)
            return Escolha(v, "novo", "NOVIDADE", "ACABOU DE CHEGAR")

    # 2. baixou o preço
    baixou = [v for v in elegiveis if v.id in postados and v.preco < postados[v.id]["preco"] - 1
              and _dias(postados[v.id]["data"], hoje) >= 3]
    if baixou:
        v = max(baixou, key=lambda v: postados[v.id]["preco"] - v.preco)
        return Escolha(v, "baixou", "BAIXOU O PREÇO", "PREÇO NOVO")

    # 3. nunca postado: começa pelos mais recentes no site
    nunca = [v for v in elegiveis if v.id not in postados]
    if nunca:
        v = max(nunca, key=lambda v: int(v.id) if v.id.isdigit() else 0)
        return Escolha(v, "nunca_postado", None, "CONFIRA NO ESTOQUE")

    # 4. repost do mais antigo
    antigos = [v for v in elegiveis if _dias(postados[v.id]["data"], hoje) >= DIAS_REPOST]
    if antigos:
        v = min(antigos, key=lambda v: postados[v.id]["data"])
        return Escolha(v, "repost", None, "AINDA DÁ TEMPO")
    return None


def registrar_estoque(estoque: list[Veiculo], estado: dict, hoje: date | None = None) -> None:
    """Guarda o que existe no estoque hoje (para detectar novidades amanhã)."""
    hoje = (hoje or date.today()).isoformat()
    atuais = {v.id for v in estoque}
    for v in estoque:
        estado["vistos"].setdefault(v.id, hoje)
    # vendidos saem da lista de vistos (se voltarem, contam como novidade)
    for vid in list(estado["vistos"]):
        if vid not in atuais:
            del estado["vistos"][vid]


def registrar_post(escolha: Escolha, estado: dict, post_id: str, hoje: date | None = None) -> None:
    hoje = (hoje or date.today()).isoformat()
    v = escolha.veiculo
    estado["postados"][v.id] = {"data": hoje, "preco": v.preco, "titulo": f"{v.titulo} {v.ano}",
                                "post_id": post_id}
    estado["historico"].append({"data": hoje, "id": v.id, "titulo": v.titulo, "motivo": escolha.motivo,
                                "preco": v.preco, "post_id": post_id})
    estado["historico"] = estado["historico"][-400:]
