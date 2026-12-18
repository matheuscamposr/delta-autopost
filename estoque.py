"""Lê o estoque de veículos direto do site da Delta."""
from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from config import LOJA, USER_AGENT

SESSION = requests.Session()
SESSION.headers["User-Agent"] = USER_AGENT


_NOMES = {"FIT": "Fit", "KA": "Ka", "UNO": "Uno", "FOX": "Fox", "SPIN": "Spin", "IDEA": "Idea"}


def bonito(txt: str, curtas_maiusculas: int = 2) -> str:
    """'HR-V' fica HR-V, 'ONIX' vira Onix, 'L200 TRITON' vira L200 Triton."""
    out = []
    for p in txt.split():
        up = p.upper()
        if up in _NOMES:
            out.append(_NOMES[up])
        elif any(ch.isdigit() for ch in p) or "-" in p or "(" in p or len(p) <= curtas_maiusculas:
            out.append(up)
        else:
            out.append(p.capitalize())
    return " ".join(out)


MIN_FOTOS = 3  # carro com menos fotos reais que isso não é postado (espera a loja colocar as fotos)


def foto_do_veiculo(url: str, veiculo_id: str) -> bool:
    """Foto real fica em .../fotos/<loja>/<id do carro>/...; carro sem foto mostra .../images/emBreve.jpg."""
    return bool(url) and "/fotos/" in url and f"/{veiculo_id}/" in url and "embreve" not in url.lower()


@dataclass
class Veiculo:
    id: str
    marca: str
    modelo: str
    versao: str
    ano: str
    km: str
    cambio: str
    combustivel: str
    cor: str
    preco: float
    url: str
    foto_capa: str
    fotos: list[str] = field(default_factory=list)
    caracteristicas: list[str] = field(default_factory=list)
    opcionais: list[str] = field(default_factory=list)
    descricao: str = ""

    @property
    def foto_ok(self) -> bool:
        """A capa é foto de verdade deste carro (e não a imagem 'em breve' do site)."""
        return foto_do_veiculo(self.foto_capa, self.id)

    @property
    def modelo_fmt(self) -> str:
        return bonito(self.modelo)

    @property
    def versao_fmt(self) -> str:
        return bonito(self.versao, curtas_maiusculas=3)

    @property
    def marca_fmt(self) -> str:
        return "Volkswagen" if self.marca.upper() == "VOLKSWAGEN" else bonito(self.marca)

    @property
    def titulo(self) -> str:
        return f"{self.marca_fmt} {self.modelo_fmt}"

    @property
    def preco_fmt(self) -> str:
        return "R$ " + f"{self.preco:,.0f}".replace(",", ".")

    @property
    def km_fmt(self) -> str:
        return self.km if self.km in ("", "N/I") else f"{self.km} km"

    def to_dict(self) -> dict:
        return asdict(self)


def _preco(txt: str) -> float:
    num = re.sub(r"[^\d,]", "", txt).replace(",", ".")
    try:
        return float(num)
    except ValueError:
        return 0.0


def _get(url: str) -> BeautifulSoup:
    r = SESSION.get(url, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def listar_estoque() -> list[Veiculo]:
    """Retorna todos os veículos da página de estoque (dados resumidos)."""
    soup = _get(urljoin(LOJA["site"], "/Veiculos"))
    veiculos = []
    for card in soup.select(".result-item"):
        link = card.select_one('a[href*="/Veiculo/"]')
        if not link:
            continue
        href = urljoin(LOJA["site"], link["href"])
        m = re.search(r"/(\d+)/detalhes", href)
        specs = {}
        for s in card.select(".vc-spec"):
            k, v = s.select_one("small"), s.select_one("strong")
            if k and v:
                specs[k.get_text(strip=True).lower()] = v.get_text(" ", strip=True).replace(" km", "")
        img = card.select_one(".result-item-image img")
        sub = card.select_one(".result-item-sub-title")
        preco = card.select_one(".price")
        veiculos.append(Veiculo(
            id=m.group(1) if m else href,
            marca=card.select_one(".vehicle-brand-name").get_text(strip=True) if card.select_one(".vehicle-brand-name") else "",
            modelo=card.select_one(".vehicle-brand-model").get_text(strip=True) if card.select_one(".vehicle-brand-model") else "",
            versao=sub.get_text(strip=True) if sub else "",
            ano=specs.get("ano", ""),
            km=specs.get("km", ""),
            cambio=specs.get("câmbio", ""),
            combustivel=specs.get("combustível", ""),
            cor=specs.get("cor", ""),
            preco=_preco(preco.get_text()) if preco else 0.0,
            url=href,
            foto_capa=img["src"] if img else "",
        ))
    return veiculos


def _secao(linhas: list[str], titulo: str, fim: set[str]) -> list[str]:
    try:
        i = linhas.index(titulo) + 1
    except ValueError:
        return []
    out = []
    for l in linhas[i:]:
        if l in fim:
            break
        out.append(l)
    return out


def detalhar(v: Veiculo) -> Veiculo:
    """Completa o veículo com todas as fotos, opcionais e descrição."""
    soup = _get(v.url)
    fotos = []
    for tag in soup.select("a[href], img[src]"):
        u = tag.get("href") or tag.get("src") or ""
        if foto_do_veiculo(u, v.id) and u not in fotos:
            fotos.append(u)
    if not fotos and v.foto_ok:
        fotos = [v.foto_capa]
    v.fotos = fotos  # só fotos reais; nunca a imagem "em breve"

    linhas = [l.strip() for l in soup.get_text("\n").split("\n") if l.strip()]
    marcos = {"Características", "Opcionais", "Sobre este Veículo", "Envie sua proposta",
              "Valor do Veículo", "Simule seu financiamento", "Veículos semelhantes"}
    v.caracteristicas = _secao(linhas, "Características", marcos)
    v.opcionais = _secao(linhas, "Opcionais", marcos)
    v.descricao = "\n".join(_secao(linhas, "Sobre este Veículo", marcos))[:3000]
    return v


if __name__ == "__main__":
    import json
    lista = listar_estoque()
    print(f"{len(lista)} veículos encontrados")
    d = detalhar(lista[0])
    print(json.dumps(d.to_dict(), ensure_ascii=False, indent=2)[:2000])
