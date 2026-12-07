"""Publicação no Instagram pela API oficial (Instagram API com login unificado).

Variáveis de ambiente:
  IG_ACCESS_TOKEN  token de usuário do sistema (SUAT) gerado no painel da Meta
  IG_USER_ID       opcional: ID da conta do Instagram. Se faltar, é descoberto pelo token
  IG_API_VERSION   opcional, padrão v27.0
"""
from __future__ import annotations

import os
import time

import requests

HOST = os.environ.get("IG_API_HOST", "https://graph.facebook.com")
_ID_DESCOBERTO: str | None = None


class ErroInstagram(RuntimeError):
    pass


def _token() -> str:
    t = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not t:
        raise ErroInstagram("variável de ambiente ausente: IG_ACCESS_TOKEN")
    return t


def contas_vinculadas() -> list[dict]:
    """Contas do Instagram que o token pode usar (login unificado)."""
    return _req("GET", "me/assigned_instagram_accounts", fields="id,username").get("data", [])


def _cfg() -> tuple[str, str]:
    global _ID_DESCOBERTO
    token = _token()
    ig_id = os.environ.get("IG_USER_ID", "").strip() or _ID_DESCOBERTO
    if not ig_id:
        contas = contas_vinculadas()
        if len(contas) != 1:
            nomes = ", ".join(f"@{c.get('username')} ({c['id']})" for c in contas) or "nenhuma"
            raise ErroInstagram(f"defina IG_USER_ID; contas disponíveis no token: {nomes}")
        ig_id = _ID_DESCOBERTO = contas[0]["id"]
    return ig_id, token


def _url(caminho: str) -> str:
    return f"{HOST}/{os.environ.get('IG_API_VERSION', 'v27.0')}/{caminho}"


def _req(metodo: str, caminho: str, **params) -> dict:
    token = _token()
    r = requests.request(metodo, _url(caminho), params=params,
                         headers={"Authorization": f"Bearer {token}"}, timeout=60)
    try:
        dados = r.json()
    except ValueError:
        dados = {"raw": r.text}
    if r.status_code >= 400 or "error" in dados:
        raise ErroInstagram(f"{metodo} {caminho} -> {r.status_code}: {dados}")
    return dados


def _aguardar(container_id: str, limite_s: int = 300, intervalo: int = 10) -> None:
    """Espera o container ficar FINISHED (a Meta baixa e processa a imagem)."""
    fim = time.time() + limite_s
    while True:
        st = _req("GET", container_id, fields="status_code").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise ErroInstagram(f"container {container_id} com status {st}")
        if time.time() > fim:
            raise ErroInstagram(f"container {container_id} demorou demais ({st})")
        time.sleep(intervalo)


def publicar_carrossel(urls_imagens: list[str], legenda: str) -> str:
    """Publica um carrossel (2 a 20 JPGs em URLs públicas). Retorna o ID do post."""
    if not 2 <= len(urls_imagens) <= 20:
        raise ErroInstagram("carrossel precisa de 2 a 20 imagens")
    ig_id, _ = _cfg()
    filhos = []
    for u in urls_imagens:
        filhos.append(_req("POST", f"{ig_id}/media", image_url=u, is_carousel_item="true")["id"])
    for c in filhos:
        _aguardar(c)
    carrossel = _req("POST", f"{ig_id}/media", media_type="CAROUSEL",
                     children=",".join(filhos), caption=legenda)["id"]
    _aguardar(carrossel)
    return _req("POST", f"{ig_id}/media_publish", creation_id=carrossel)["id"]


def publicar_imagem(url_imagem: str, legenda: str) -> str:
    """Post de imagem única no feed."""
    ig_id, _ = _cfg()
    c = _req("POST", f"{ig_id}/media", image_url=url_imagem, caption=legenda)["id"]
    _aguardar(c)
    return _req("POST", f"{ig_id}/media_publish", creation_id=c)["id"]


def publicar_story(url_imagem: str) -> str:
    ig_id, _ = _cfg()
    c = _req("POST", f"{ig_id}/media", media_type="STORIES", image_url=url_imagem)["id"]
    _aguardar(c)
    return _req("POST", f"{ig_id}/media_publish", creation_id=c)["id"]


def limite_publicacao() -> dict:
    ig_id, _ = _cfg()
    return _req("GET", f"{ig_id}/content_publishing_limit", fields="quota_usage,config")


def verificar() -> str:
    """Confere token, conta e cota de publicação. Retorna um resumo legível."""
    contas = contas_vinculadas()
    linhas = [f"Token OK. Contas do Instagram liberadas: {len(contas)}"]
    for c in contas:
        linhas.append(f"  @{c.get('username')}  ID: {c['id']}")
    ig_id, _ = _cfg()
    linhas.append(f"Conta usada pelo robô: {ig_id}")
    try:
        lim = limite_publicacao().get("data", [{}])[0]
        linhas.append(f"Posts via API nas últimas 24h: {lim.get('quota_usage')} de "
                      f"{lim.get('config', {}).get('quota_total')}")
    except ErroInstagram as e:
        linhas.append(f"(não consegui ler a cota: {e})")
    return "\n".join(linhas)
