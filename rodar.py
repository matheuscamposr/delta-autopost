"""Robô de posts da Delta Veículos.

Calendário (ver agenda.py):
  data comemorativa -> post + story de comemoração (inclusive domingo)
  quarta, a cada 15 dias -> carrossel de dica (ou quando não houver carro para postar)
  domingo           -> nada (a não ser data comemorativa)
  demais dias       -> carro do estoque (carrossel + story)

Comandos:
  python rodar.py preparar      gera artes + legenda do dia em ./publicar
  python rodar.py publicar      publica o que está em ./publicar (precisa MIDIA_BASE_URL)
  python rodar.py calendario    mostra o que será postado nos próximos 30 dias
  python rodar.py conta         confere se o token do Instagram funciona

Variáveis:
  MIDIA_BASE_URL  endereço público onde a pasta ./publicar foi colocada
  DRY_RUN=1       faz tudo, menos chamar a API do Instagram
  HOJE=AAAA-MM-DD simula outra data (para testes)
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

import agenda
import conteudo
import instagram
from arte import gerar_carrossel, story
from arte_conteudo import gerar_data, gerar_dica
from estoque import Veiculo, detalhar, listar_estoque
from legenda import gerar_legenda

BASE = Path(__file__).parent
PASTA = BASE / "publicar"
PLANO = PASTA / "plano.json"


def hoje() -> date:
    h = os.environ.get("HOJE")
    return date.fromisoformat(h) if h else date.today()


def _salvar_plano(plano: dict) -> None:
    PLANO.write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")


def _preparar_dica(item: dict) -> int:
    slides = gerar_dica(item, PASTA)
    legenda = conteudo.legenda_dica(item)
    (PASTA / "legenda.txt").write_text(legenda, encoding="utf-8")
    _salvar_plano({"tipo": "dica", "id": item["id"], "slides": [p.name for p in slides],
                   "story": None, "legenda": legenda})
    print(f"Dica: {item['titulo']} ({len(slides)} slides)")
    return 0


def preparar() -> int:
    estado = agenda.carregar_estado()
    if PASTA.exists():
        shutil.rmtree(PASTA)
    # o workflow roda em dois horários (o 2º é reserva): se já postou hoje, não posta de novo
    if any(h.get("data") == hoje().isoformat() for h in estado["historico"]):
        print(f"{hoje()}: já houve post hoje, nada a fazer.")
        return 0
    tipo, item = agenda.tipo_do_dia(estado, hoje())
    print(f"{hoje()} -> {tipo}")

    if tipo == "nada":
        print("Dia de descanso, nada para postar.")
        return 0

    if tipo == "festa":
        post, st = gerar_data(item, PASTA)
        _salvar_plano({"tipo": "festa", "id": item["id"], "slides": [post.name], "story": st.name,
                       "legenda": item["legenda"]})
        print(f"Comemoração: {item['titulo']}")
        return 0

    if tipo == "dica":
        return _preparar_dica(item)

    # veículo
    estoque = listar_estoque()
    print(f"Estoque: {len(estoque)} veículos")
    esc = agenda.escolher(estoque, estado, hoje())
    if not esc:
        print("Nenhum veículo elegível hoje: posta uma dica no lugar.")
        PASTA.mkdir(parents=True, exist_ok=True)
        return _preparar_dica(agenda.proxima_dica(estado))
    v = detalhar(esc.veiculo)
    print(f"Escolhido: {v.titulo} {v.ano} {v.preco_fmt} (motivo: {esc.motivo})")
    slides = gerar_carrossel(v, PASTA, selo=esc.selo)
    story(v, esc.chamada_story).save(PASTA / "story.jpg", "JPEG", quality=92)
    legenda, origem = gerar_legenda(v)
    if esc.motivo == "baixou":
        legenda = "🔥 BAIXOU O PREÇO!\n\n" + legenda
    (PASTA / "legenda.txt").write_text(legenda, encoding="utf-8")
    print(f"Legenda: {'IA (Claude)' if origem == 'ia' else 'modelo pronto (sem custo)'}")
    _salvar_plano({
        "tipo": "veiculo", "id": v.id, "veiculo": v.to_dict(), "motivo": esc.motivo, "selo": esc.selo,
        "chamada_story": esc.chamada_story, "slides": [p.name for p in slides], "story": "story.jpg",
        "legenda": legenda, "legenda_origem": origem, "estoque": [x.to_dict() for x in estoque],
    })
    print(f"{len(slides)} slides + story prontos")
    return 0


def publicar() -> int:
    if not PLANO.exists():
        print("Nada preparado.")
        return 0
    plano = json.loads(PLANO.read_text(encoding="utf-8"))
    tipo = plano["tipo"]

    if os.environ.get("DRY_RUN") == "1":
        post_id = "dry-run"
        print(f"[DRY_RUN] publicaria {tipo} {plano['id']} com {len(plano['slides'])} imagem(ns)")
    else:
        base = os.environ["MIDIA_BASE_URL"].rstrip("/")
        urls = [f"{base}/{n}" for n in plano["slides"]]
        if len(urls) == 1:
            post_id = instagram.publicar_imagem(urls[0], plano["legenda"])
        else:
            post_id = instagram.publicar_carrossel(urls, plano["legenda"])
        print(f"Post publicado: {post_id}")
        if plano.get("story"):
            try:
                sid = instagram.publicar_story(base + "/" + plano["story"])
                print(f"Story publicado: {sid}")
            except instagram.ErroInstagram as e:
                print(f"aviso: story não publicado ({e})")

    estado = agenda.carregar_estado()
    if tipo == "veiculo":
        v = Veiculo(**plano["veiculo"])
        esc = agenda.Escolha(v, plano["motivo"], plano["selo"], plano["chamada_story"])
        agenda.registrar_post(esc, estado, post_id, hoje())
        agenda.registrar_estoque([Veiculo(**d) for d in plano["estoque"]], estado, hoje())
    else:
        agenda.registrar_conteudo(tipo, plano["id"], estado, post_id, hoje())
    agenda.salvar_estado(estado)
    return 0


def calendario(dias: int = 30) -> int:
    estado = agenda.carregar_estado()
    nomes = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
    simul = json.loads(json.dumps(estado))
    for i in range(dias):
        d = hoje() + timedelta(days=i)
        tipo, item = agenda.tipo_do_dia(simul, d)
        desc = {"festa": lambda: item["titulo"], "dica": lambda: item["titulo"],
                "veiculo": lambda: "carro do estoque", "nada": lambda: "-"}[tipo]()
        print(f"{d:%d/%m} {nomes[d.weekday()]}  {tipo:8} {desc}")
        if tipo in ("festa", "dica"):
            agenda.registrar_conteudo(tipo, item["id"], simul, "sim", d)
    return 0


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "preparar":
        return preparar()
    if cmd == "publicar":
        return publicar()
    if cmd == "calendario":
        return calendario(int(sys.argv[2]) if len(sys.argv) > 2 else 30)
    if cmd == "conta":
        print(instagram.verificar())
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
