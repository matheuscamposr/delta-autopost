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
# Segunda, quarta e sexta: carro. Terça, quinta e sábado: conteúdo para engajar (organico.py),
# com um carro do estoque no story. Assim o feed nunca fica com um carro atrás do outro.
DIAS_DESCANSO = {6}    # domingo: só posta se for data comemorativa


def tipo_do_dia(estado: dict, hoje: date | None = None) -> tuple[str, dict | None]:
    """Retorna ('festa', data) | ('dica', dica) | ('organico', item) | ('veiculo', None) | ('nada', None)."""
    import conteudo
    import organico
    hoje = hoje or date.today()
    festa = conteudo.data_festiva(hoje)
    if festa and festa["id"] not in estado["festas"]:
        return "festa", festa
    if hoje.weekday() in DIAS_DESCANSO:
        return "nada", None
    formato = organico.formato_do_dia(hoje)
    if formato == "dica" and dica_recente(estado, hoje):
        formato = "mito"
    if formato == "dica":
        return "dica", proxima_dica(estado)
    if formato:
        return "organico", organico.proximo(formato, estado)
    return "veiculo", None


DIAS_SEM_DICA = 7  # se já saiu dica (inclusive extra programada) nesse intervalo, o dia de dica vira "mito ou verdade"


def dica_recente(estado: dict, hoje: date) -> bool:
    for h in estado["historico"]:
        if h.get("tipo") == "dica" and 0 <= _dias(h["data"], hoje) < DIAS_SEM_DICA:
            return True
    return False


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


def registrar_organico(item: dict, estado: dict, post_id: str, story_id: str | None, hoje: date) -> None:
    d = hoje.isoformat()
    estado.setdefault("organicos", []).append(
        {"data": d, "formato": item["formato"], "id": item["id"], "carros": item["carros"]})
    estado["historico"].append({"data": d, "tipo": "organico", "id": f"{item['formato']}:{item['id']}",
                                "post_id": post_id})
    if item.get("story_carro") and story_id:
        estado["stories"][item["story_carro"]] = d


def carregar_estado() -> dict:
    estado = {}
    if ESTADO.exists():
        estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    for k, v in {"postados": {}, "vistos": {}, "historico": [], "dicas": [], "festas": [],
                 "extras_feitos": [], "stories": {}, "organicos": []}.items():
        estado.setdefault(k, v)
    return estado


def salvar_estado(estado: dict) -> None:
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2), encoding="utf-8")


def _dias(iso: str, hoje: date) -> int:
    return (hoje - datetime.fromisoformat(iso).date()).days


def escolher(estoque: list[Veiculo], estado: dict, hoje: date | None = None,
             excluir: set | None = None) -> Escolha | None:
    hoje = hoje or date.today()
    excluir = excluir or set()
    postados, vistos = estado["postados"], estado["vistos"]
    primeira_execucao = not vistos
    # sem foto real (imagem "em breve" do site) o carro não entra: espera as fotos
    elegiveis = [v for v in estoque if 0 < v.preco <= PRECO_MAX and v.foto_ok and v.id not in excluir]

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


DIAS_STORY = 14  # o mesmo carro não volta aos stories antes disso


def escolher_story(estoque: list[Veiculo], estado: dict, hoje: date | None = None,
                   excluir: set | None = None) -> Veiculo | None:
    """Carro para story de destaque: de preferência um que ainda não apareceu no feed."""
    hoje = hoje or date.today()
    excluir = excluir or set()
    st, postados = estado.get("stories", {}), estado["postados"]
    hoje_iso = hoje.isoformat()
    elegiveis = [v for v in estoque if 0 < v.preco <= PRECO_MAX and v.foto_ok and v.id not in excluir
                 and (v.id not in st or _dias(st[v.id], hoje) >= DIAS_STORY)
                 and postados.get(v.id, {}).get("data") != hoje_iso]  # não repete o carro do feed de hoje
    if not elegiveis:
        return None
    fora_do_feed = [v for v in elegiveis if v.id not in postados]
    pool = fora_do_feed or elegiveis
    # sorteio (repetível no mesmo dia) para variar marcas e faixas de preço
    import random
    pool = sorted(pool, key=lambda v: v.id)
    return random.Random(f"{hoje_iso}-{len(st)}-{len(excluir)}").choice(pool)


def registrar_estoque(estoque: list[Veiculo], estado: dict, hoje: date | None = None,
                      retidos: set | None = None) -> None:
    """Guarda o que existe no estoque hoje (para detectar novidades amanhã).

    `retidos` (cadastro com problema ou poucas fotos) não viram vistos: se eram novidade, continuam sendo.
    """
    retidos = retidos or set()
    hoje = (hoje or date.today()).isoformat()
    atuais = {v.id for v in estoque}
    for v in estoque:
        if v.foto_ok and v.id not in retidos:  # carro ainda sem foto continua contando como novidade quando as fotos chegarem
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
