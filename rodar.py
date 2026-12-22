"""Robô de posts da Delta Veículos.

O robô acorda várias vezes por dia e posta o que estiver na hora (ver pendencias.py):

Post do dia (a partir das 11h30, um por dia; ver agenda.py):
  data comemorativa       -> post + story de comemoração (inclusive domingo)
  segunda, quarta e sexta -> carro do estoque (carrossel + story)
  terça, quinta e sábado  -> conteúdo para engajar (organico.py) + story com um carro do estoque
  domingo                 -> nada (a não ser data comemorativa)

Extras programados (programados.json), no horário marcado:
  dica         -> carrossel de dica + story da dica      {"dica": "<id da dica>"}
  story_dica   -> só story com a dica                    {"dica": "<id da dica>"}
  story_carro  -> só story com um carro do estoque em destaque

Comandos:
  python rodar.py preparar      gera artes + legendas do que está pendente em ./publicar
  python rodar.py publicar      publica o que está em ./publicar (precisa MIDIA_BASE_URL)
  python rodar.py calendario    mostra o post do dia dos próximos 30 dias e os extras
  python rodar.py conta         confere se o token do Instagram funciona

Variáveis:
  MIDIA_BASE_URL  endereço público onde a pasta ./publicar foi colocada
  DRY_RUN=1       faz tudo, menos chamar a API do Instagram (e não grava histórico)
  SIMULAR=1       não grava nada no histórico
  HOJE=AAAA-MM-DD simula o post do dia de outra data (para testes)
  AGORA="AAAA-MM-DD HH:MM" simula outro horário (para testes)
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

import agenda
import conferencia
import conteudo
import instagram
import organico
import pendencias
from arte import gerar_carrossel, story
from arte_conteudo import gerar_data, gerar_dica, story_dica
from estoque import MIN_FOTOS, Veiculo, detalhar, listar_estoque
from legenda import gerar_legenda

BASE = Path(__file__).parent
PASTA = BASE / "publicar"
PLANO = PASTA / "plano.json"
AVISO = BASE / "aviso.md"  # texto da Issue que o workflow abre quando há cadastro com problema


def hoje() -> date:
    return pendencias.agora().date()


def _simulando() -> bool:
    return os.environ.get("SIMULAR") == "1" or os.environ.get("DRY_RUN") == "1"


def _dica(dica_id: str) -> dict:
    for d in conteudo.DICAS:
        if d["id"] == dica_id:
            return d
    raise ValueError(f"dica '{dica_id}' não existe (ids: {', '.join(d['id'] for d in conteudo.DICAS)})")


# ---------------------------------------------------------------- preparar
class Estoque:
    """Baixa o estoque do site uma vez só por execução."""
    _lista = None

    @classmethod
    def lista(cls) -> list[Veiculo]:
        if cls._lista is None:
            cls._lista = listar_estoque()
            print(f"Estoque: {len(cls._lista)} veículos")
        return cls._lista


def _item_dica(dica: dict, pasta: Path, com_story: bool) -> dict:
    slides = gerar_dica(dica, pasta)
    st = None
    if com_story:
        story_dica(dica, "NOVA DICA NO FEED").save(pasta / "story.jpg", "JPEG", quality=92)
        st = "story.jpg"
    legenda = conteudo.legenda_dica(dica)
    (pasta / "legenda.txt").write_text(legenda, encoding="utf-8")
    return {"tipo": "dica", "id": dica["id"], "slides": [p.name for p in slides], "story": st,
            "legenda": legenda}


def _avisar(estoque: list[Veiculo], retidos: dict, estado: dict) -> None:
    """Deixa o aviso pronto para o workflow. Um problema aqui nunca impede o post."""
    try:
        texto = conferencia.texto_aviso(estoque, retidos, estado)
        if texto:
            AVISO.write_text(texto, encoding="utf-8")
        if not _simulando():
            agenda.salvar_estado(estado)
    except Exception as e:
        print(f"aviso: não foi possível preparar o aviso ({e})")


def _conferir_estoque(estado: dict) -> tuple[list[Veiculo], dict]:
    """Estoque do site e os carros retidos por cadastro com problema (já deixa o aviso pronto)."""
    estoque = Estoque.lista()
    sem_foto = [v for v in estoque if not v.foto_ok]
    if sem_foto:
        print(f"Sem foto no site (ficam para quando tiverem fotos): {', '.join(v.titulo for v in sem_foto)}")
    retidos = conferencia.conferir(estoque, estado, hoje())
    for x in estoque:
        if x.id in retidos:
            print(f"Retido {x.titulo} {x.ano} (ID {x.id}): {'; '.join(retidos[x.id])}")
    _avisar(estoque, retidos, estado)
    return estoque, retidos


def _item_organico(conteudo_dia: dict, estado: dict, pasta: Path) -> dict:
    """Post para engajar no feed + um carro do estoque no story."""
    try:
        estoque, retidos = _conferir_estoque(estado)
    except Exception as e:  # site fora do ar não impede o conteúdo que não usa carro
        print(f"aviso: estoque indisponível ({e})")
        estoque, retidos = [], {}
    c, slides, legenda, carros = organico.montar(conteudo_dia, estoque, estado, hoje(), set(retidos))
    arquivos = organico.salvar(slides, pasta)
    (pasta / "legenda.txt").write_text(legenda, encoding="utf-8")
    st = v = None
    try:
        v = agenda.escolher_story(estoque, estado, hoje(), set(retidos) | set(carros))
        if v:
            story(v, "DESTAQUE DO ESTOQUE").save(pasta / "story.jpg", "JPEG", quality=92)
            st = "story.jpg"
            print(f"Story: {v.titulo} {v.ano}")
    except Exception as e:
        print(f"aviso: story do carro não gerado ({e})")
    return {"tipo": "organico", "formato": c["formato"], "id": c["id"], "carros": carros,
            "slides": [p.name for p in arquivos], "story": st, "story_carro": v.id if st else None,
            "legenda": legenda}


def _preparar_diario(estado: dict, pasta: Path) -> dict | None:
    tipo, item = agenda.tipo_do_dia(estado, hoje())
    print(f"Post do dia {hoje():%d/%m}: {tipo}")
    if tipo == "nada":
        if not _simulando():  # registra para as próximas execuções do dia não tentarem de novo
            estado["historico"].append({"data": hoje().isoformat(), "tipo": "descanso"})
            agenda.salvar_estado(estado)
        print("Dia de descanso.")
        return None
    pasta.mkdir(parents=True, exist_ok=True)

    if tipo == "festa":
        post, st = gerar_data(item, pasta)
        print(f"Comemoração: {item['titulo']}")
        return {"tipo": "festa", "id": item["id"], "slides": [post.name], "story": st.name,
                "legenda": item["legenda"]}

    if tipo == "dica":
        print(f"Dica: {item['titulo']}")
        return _item_dica(item, pasta, com_story=False)

    if tipo == "organico":
        print(f"Conteúdo: {item['titulo']}")
        try:
            return _item_organico(item, estado, pasta)
        except Exception as e:  # nunca deixa o dia sem post
            dica = agenda.proxima_dica(estado)
            print(f"aviso: conteúdo falhou ({e}); posta a dica '{dica['titulo']}' no lugar.")
            return _item_dica(dica, pasta, com_story=False)

    estoque, retidos = _conferir_estoque(estado)
    pulados: set = set(retidos)
    while True:
        esc = agenda.escolher(estoque, estado, hoje(), excluir=pulados)
        if not esc:
            dica = agenda.proxima_dica(estado)
            print(f"Nenhum veículo elegível hoje: posta a dica '{dica['titulo']}' no lugar.")
            return _item_dica(dica, pasta, com_story=False)
        v = detalhar(esc.veiculo)
        if len(v.fotos) >= MIN_FOTOS:
            break
        print(f"Pulando {v.titulo} {v.ano}: só {len(v.fotos)} foto(s) real(is) no anúncio (mínimo {MIN_FOTOS})")
        pulados.add(v.id)
    print(f"Carro: {v.titulo} {v.ano} {v.preco_fmt} (motivo: {esc.motivo}, {len(v.fotos)} fotos)")
    slides = gerar_carrossel(v, pasta, selo=esc.selo)
    story(v, esc.chamada_story).save(pasta / "story.jpg", "JPEG", quality=92)
    legenda, origem = gerar_legenda(v)
    if esc.motivo == "baixou":
        legenda = "🔥 BAIXOU O PREÇO!\n\n" + legenda
    (pasta / "legenda.txt").write_text(legenda, encoding="utf-8")
    print(f"Legenda: {'IA (Claude)' if origem == 'ia' else 'modelo pronto (sem custo)'}")
    return {"tipo": "veiculo", "id": v.id, "veiculo": v.to_dict(), "motivo": esc.motivo, "selo": esc.selo,
            "chamada_story": esc.chamada_story, "slides": [p.name for p in slides], "story": "story.jpg",
            "legenda": legenda,
            # pulados não entram como "vistos": se eram novidade, continuam sendo depois
            "estoque": [x.to_dict() for x in estoque], "retidos": sorted(pulados)}


def _preparar_extra(prog: dict, estado: dict, pasta: Path, ja_escolhidos: set) -> dict | None:
    pasta.mkdir(parents=True, exist_ok=True)
    tipo = prog["tipo"]
    print(f"Extra {prog['id']} (marcado para {prog['quando']}): {tipo}")
    if tipo == "dica":
        item = _item_dica(_dica(prog["dica"]), pasta, com_story=True)
    elif tipo == "story_dica":
        d = _dica(prog["dica"])
        story_dica(d, prog.get("chamada", "DICA RÁPIDA")).save(pasta / "story.jpg", "JPEG", quality=92)
        item = {"tipo": "story_dica", "id": d["id"], "slides": [], "story": "story.jpg"}
    elif tipo == "story_carro":
        retidos = conferencia.conferir(Estoque.lista(), estado, hoje())
        v = agenda.escolher_story(Estoque.lista(), estado, hoje(), ja_escolhidos | set(retidos))
        if not v:
            print("  nenhum carro disponível para story")
            return None
        ja_escolhidos.add(v.id)
        print(f"  carro: {v.titulo} {v.ano} {v.preco_fmt}")
        story(v, prog.get("chamada", "DESTAQUE DO ESTOQUE")).save(pasta / "story.jpg", "JPEG", quality=92)
        item = {"tipo": "story_carro", "id": v.id, "slides": [], "story": "story.jpg"}
    else:
        print(f"  tipo desconhecido: {tipo}")
        return None
    item["programado"] = prog["id"]
    return item


def preparar() -> int:
    estado = agenda.carregar_estado()
    if PASTA.exists():
        shutil.rmtree(PASTA)
    PASTA.mkdir()
    AVISO.unlink(missing_ok=True)
    ag = pendencias.agora()
    teste = bool(os.environ.get("HOJE"))  # teste de data: sempre gera o post do dia daquela data
    itens = []

    if teste or pendencias.diario_pendente(estado, ag):
        item = _preparar_diario(estado, PASTA / "diario")
        if item:
            item["pasta"] = "diario"
            itens.append(item)

    escolhidos: set = set()
    for prog in ([] if teste else pendencias.extras_pendentes(estado, pendencias.carregar_programados(), ag)):
        try:
            item = _preparar_extra(prog, estado, PASTA / prog["id"], escolhidos)
        except Exception as e:  # um extra com problema não impede os outros
            print(f"  erro ao preparar {prog['id']}: {e}")
            continue
        if item:
            item["pasta"] = prog["id"]
            itens.append(item)

    if not itens:
        print("Nada para postar agora.")
        shutil.rmtree(PASTA)
        return 0
    PLANO.write_text(json.dumps({"itens": itens}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(itens)} item(ns) pronto(s): {', '.join(i['tipo'] for i in itens)}")
    return 0


# ---------------------------------------------------------------- publicar
def _publicar_item(item: dict, base: str | None) -> tuple[str | None, str | None]:
    """Publica o post (se houver slides) e o story (se houver). Retorna (post_id, story_id)."""
    if os.environ.get("DRY_RUN") == "1":
        print(f"[DRY_RUN] {item['tipo']} {item['id']}: {len(item['slides'])} imagem(ns)"
              + (" + story" if item.get("story") else ""))
        return ("dry-run" if item["slides"] else None), ("dry-run" if item.get("story") else None)
    url = f"{base}/{item['pasta']}"
    post_id = story_id = None
    if item["slides"]:
        urls = [f"{url}/{n}" for n in item["slides"]]
        if len(urls) == 1:
            post_id = instagram.publicar_imagem(urls[0], item["legenda"])
        else:
            post_id = instagram.publicar_carrossel(urls, item["legenda"])
        print(f"Post publicado ({item['tipo']} {item['id']}): {post_id}")
    if item.get("story"):
        try:
            story_id = instagram.publicar_story(f"{url}/{item['story']}")
            print(f"Story publicado ({item['tipo']} {item['id']}): {story_id}")
        except instagram.ErroInstagram as e:
            if not item["slides"]:  # item que é só story: falha de verdade
                raise
            print(f"aviso: story não publicado ({e})")
    return post_id, story_id


def _registrar(item: dict, estado: dict, post_id: str | None, story_id: str | None) -> None:
    d = hoje()
    tipo = item["tipo"]
    if "programado" in item:
        estado["extras_feitos"].append(item["programado"])
        estado["historico"].append({"data": d.isoformat(), "tipo": tipo, "id": item["id"], "extra": True,
                                    "programado": item["programado"], "post_id": post_id,
                                    "story_id": story_id})
        if tipo == "dica":
            estado["dicas"].append(item["id"])
        if tipo == "story_carro":
            estado["stories"][item["id"]] = d.isoformat()
    elif tipo == "veiculo":
        v = Veiculo(**item["veiculo"])
        esc = agenda.Escolha(v, item["motivo"], item["selo"], item["chamada_story"])
        agenda.registrar_post(esc, estado, post_id, d)
        agenda.registrar_estoque([Veiculo(**x) for x in item["estoque"]], estado, d,
                                 retidos=set(item.get("retidos", [])))
    elif tipo == "organico":
        agenda.registrar_organico(item, estado, post_id, story_id, d)
    else:
        agenda.registrar_conteudo(tipo, item["id"], estado, post_id, d)
    estado["historico"] = estado["historico"][-400:]


def publicar() -> int:
    if not PLANO.exists():
        print("Nada preparado.")
        return 0
    itens = json.loads(PLANO.read_text(encoding="utf-8"))["itens"]
    base = os.environ.get("MIDIA_BASE_URL", "").rstrip("/") or None
    falhas = 0
    for item in itens:
        try:
            post_id, story_id = _publicar_item(item, base)
        except Exception as e:  # segue para o próximo; a execução termina como falha no fim
            falhas += 1
            print(f"ERRO ao publicar {item['tipo']} {item['id']}: {e}")
            continue
        if not _simulando():
            estado = agenda.carregar_estado()
            _registrar(item, estado, post_id, story_id)
            agenda.salvar_estado(estado)
    return 1 if falhas else 0


# ---------------------------------------------------------------- outros
def calendario(dias: int = 30) -> int:
    estado = agenda.carregar_estado()
    nomes = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
    simul = json.loads(json.dumps(estado))
    for i in range(dias):
        d = hoje() + timedelta(days=i)
        tipo, item = agenda.tipo_do_dia(simul, d)
        desc = {"festa": lambda: item["titulo"], "dica": lambda: item["titulo"],
                "organico": lambda: f"{item['formato']}: {item['titulo']}",
                "veiculo": lambda: "carro do estoque", "nada": lambda: "-"}[tipo]()
        print(f"{d:%d/%m} {nomes[d.weekday()]}  {tipo:8} {desc}")
        if tipo in ("festa", "dica"):
            agenda.registrar_conteudo(tipo, item["id"], simul, "sim", d)
        elif tipo == "organico":
            agenda.registrar_organico({**item, "carros": []}, simul, "sim", None, d)
    progs = [p for p in pendencias.carregar_programados() if p["id"] not in estado["extras_feitos"]]
    if progs:
        print("\nExtras programados:")
        for p in sorted(progs, key=lambda p: p["quando"]):
            print(f"  {p['quando']}  {p['tipo']:12} {p.get('dica', '')}")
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
