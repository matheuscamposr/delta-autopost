"""Testes sem internet: agenda e sequência de chamadas da API (simulada)."""
from datetime import date
from unittest import mock

import agenda
import instagram
from estoque import Veiculo


def carro(id, preco=50000, foto=True, **mudancas):
    capa = f"https://www.autocerto.com/fotos/3010/{id}/1_0001.jpg" if foto else "https://www.autocerto.com/images/emBreve.jpg"
    dados = dict(id=str(id), marca="FIAT", modelo="TORO", versao="X", ano="2020/2020", km="80.000",
                 cambio="Manual", combustivel="Flex", cor="Azul", preco=preco, url="u", foto_capa=capa)
    return Veiculo(**{**dados, **mudancas})


def test_conferencia():
    import conferencia
    d = date(2026, 12, 22)

    def erros(postados=None, **m):
        return " | ".join(conferencia.problemas(carro(1, **m), d, postados))
    assert erros() == ""
    caminhao = dict(marca="VOLKSWAGEN", modelo="8.150", versao="E DELIVERY 2P (DIESEL)", ano="2008/2009", preco=145000)
    assert erros(**caminhao, km="318.912") == ""
    assert "km alto" in erros(**caminhao, km="3.189.120")  # o erro de 15/12
    assert "km alto" in erros(km="800.000")
    assert "km baixo" in erros(km="800")
    assert erros(ano="2026/2027", km="50") == ""  # quase zero km é normal em carro novo
    assert "não informado" in erros(km="N/I") and "não informado" in erros(km="")
    assert "km inválido" in erros(km="80.00")
    assert "ano" in erros(ano="") and "ano estranho" in erros(ano="2220/2021") and "ano estranho" in erros(ano="2010/2020")
    assert "falta preencher: câmbio" in erros(cambio="")
    assert "sem preço" in erros(preco=0) and "preço baixo" in erros(preco=4990)
    assert "preço caiu" in erros(preco=15000, postados={"1": {"preco": 50000}})
    assert erros(preco=45000, postados={"1": {"preco": 50000}}) == ""

    # retido: escolhe outro, não vira "visto" (nem perde o registro se já era) e volta como novidade
    est = {"postados": {}, "vistos": {"1": "2026-12-01", "3": "2026-12-01"}, "historico": []}
    estoque = [carro(1), carro(9, km="N/I"), carro(3, km="N/I")]
    ret = conferencia.conferir(estoque, est, d)
    assert set(ret) == {"9", "3"}
    assert agenda.escolher(estoque, est, d, excluir=set(ret)).veiculo.id == "1"
    agenda.registrar_estoque(estoque, est, d, retidos=set(ret))
    assert "9" not in est["vistos"] and est["vistos"]["3"] == "2026-12-01"
    assert agenda.escolher([carro(1), carro(9)], est, d).motivo == "novo"

    # aviso: só uma vez por problema; avisa de novo se o problema mudar
    aviso = conferencia.texto_aviso(estoque, ret, est)
    assert "ID 9" in aviso and "ID 3" in aviso and "ID 1)" not in aviso
    assert conferencia.texto_aviso(estoque, ret, est) is None
    estoque[1] = carro(9, km="9.000.000")
    aviso = conferencia.texto_aviso(estoque, conferencia.conferir(estoque, est, d), est)
    assert "ID 9" in aviso and "ID 3" not in aviso
    assert "sem foto" in conferencia.texto_aviso([carro(4, foto=False)], {}, est)

    with mock.patch.object(conferencia, "liberados", return_value={"9"}):
        assert set(conferencia.conferir(estoque, est, d)) == {"3"}
    print("conferencia ok")


def test_sem_foto():
    from estoque import foto_do_veiculo
    assert foto_do_veiculo("https://www.autocerto.com/fotos/3010/5932591/1_011039.jpg", "5932591")
    assert not foto_do_veiculo("https://www.autocerto.com/images/emBreve.jpg", "5932591")
    assert not foto_do_veiculo("https://www.autocerto.com/fotos/3010/111/1.jpg", "5932591")  # foto de outro carro
    assert not foto_do_veiculo("", "1")

    est = {"postados": {}, "vistos": {"1": "2026-12-17"}, "historico": []}
    d = date(2026, 12, 18)
    # carro novo ainda sem foto: não é postado, vai outro
    estoque = [carro(1), carro(5, foto=False)]
    e = agenda.escolher(estoque, est, d)
    assert e.veiculo.id == "1" and e.motivo == "nunca_postado", e
    # e não vira "visto": quando as fotos chegarem, ainda é NOVIDADE
    agenda.registrar_post(e, est, "p", d); agenda.registrar_estoque(estoque, est, d)
    assert "5" not in est["vistos"]
    e = agenda.escolher([carro(1), carro(5)], est, date(2026, 12, 19))
    assert e.veiculo.id == "5" and e.motivo == "novo"
    # só carros sem foto: nenhum elegível (o robô posta dica no lugar)
    assert agenda.escolher([carro(7, foto=False)], {"postados": {}, "vistos": {}, "historico": []}, d) is None
    # pulado depois de ver o anúncio (poucas fotos): escolhe o próximo
    e = agenda.escolher([carro(1), carro(5)], est, date(2026, 12, 19), excluir={"5"})
    assert e is None or e.veiculo.id != "5"
    # story de carro também nunca usa carro sem foto
    assert agenda.escolher_story([carro(8, foto=False)], est, d) is None
    print("sem foto ok")


def test_agenda():
    est = {"postados": {}, "vistos": {}, "historico": []}
    estoque = [carro(1), carro(2), carro(3, 900000)]
    d1 = date(2026, 12, 8)

    e = agenda.escolher(estoque, est, d1)
    assert e.motivo == "nunca_postado" and e.veiculo.id == "2", e  # mais recente, ignora caminhão caro
    agenda.registrar_post(e, est, "p1", d1); agenda.registrar_estoque(estoque, est, d1)

    e = agenda.escolher(estoque, est, d1)
    assert e.veiculo.id == "1"
    agenda.registrar_post(e, est, "p2", d1); agenda.registrar_estoque(estoque, est, d1)

    # chega carro novo
    estoque2 = estoque + [carro(9)]
    e = agenda.escolher(estoque2, est, d1)
    assert e.motivo == "novo" and e.veiculo.id == "9" and e.selo == "NOVIDADE"
    agenda.registrar_post(e, est, "p3", d1); agenda.registrar_estoque(estoque2, est, d1)

    # tudo postado, nada a repostar ainda
    assert agenda.escolher(estoque2, est, d1) is None

    # preço do carro 1 baixa 5 dias depois
    estoque3 = [carro(1, 45000), carro(2), carro(9)]
    e = agenda.escolher(estoque3, est, date(2026, 12, 13))
    assert e.motivo == "baixou" and e.veiculo.id == "1"
    agenda.registrar_post(e, est, "p4", date(2026, 12, 13))

    # 31 dias depois: repost do mais antigo
    e = agenda.escolher(estoque3, est, date(2027, 1, 9))
    assert e.motivo == "repost" and e.veiculo.id in ("2", "9")
    print("agenda ok")


def test_api():
    chamadas = []

    def falso(metodo, url, params=None, headers=None, timeout=None):
        chamadas.append((metodo, url.split("v27.0/")[1], dict(params or {})))
        r = mock.Mock(status_code=200)
        if metodo == "GET":
            r.json.return_value = {"status_code": "FINISHED"}
        else:
            r.json.return_value = {"id": f"c{len(chamadas)}"}
        return r

    env = {"IG_USER_ID": "123", "IG_ACCESS_TOKEN": "tok"}
    with mock.patch.dict("os.environ", env), mock.patch("requests.request", side_effect=falso):
        pid = instagram.publicar_carrossel(["http://a/1.jpg", "http://a/2.jpg"], "legenda")
    posts = [c for c in chamadas if c[0] == "POST"]
    assert posts[0][2] == {"image_url": "http://a/1.jpg", "is_carousel_item": "true"}
    assert posts[2][2]["media_type"] == "CAROUSEL" and posts[2][2]["children"] == "c1,c2"
    assert posts[3][1] == "123/media_publish" and posts[3][2]["creation_id"].startswith("c")
    assert pid.startswith("c")
    assert chamadas[0][1].startswith("123/")
    print("api ok:", len(chamadas), "chamadas")

    # sem IG_USER_ID: descobre pelo token (login unificado)
    chamadas.clear()
    instagram._ID_DESCOBERTO = None

    def falso2(metodo, url, params=None, headers=None, timeout=None):
        caminho = url.split("v27.0/")[1]
        chamadas.append((metodo, caminho))
        r = mock.Mock(status_code=200)
        if caminho == "me/assigned_instagram_accounts":
            r.json.return_value = {"data": [{"id": "1784", "username": "deltaveiculosbh"}]}
        elif metodo == "GET":
            r.json.return_value = {"status_code": "FINISHED"}
        else:
            r.json.return_value = {"id": "m1"}
        return r

    with mock.patch.dict("os.environ", {"IG_ACCESS_TOKEN": "tok"}, clear=True), \
            mock.patch("requests.request", side_effect=falso2):
        instagram.publicar_imagem("http://a/1.jpg", "oi")
    assert chamadas[0] == ("GET", "me/assigned_instagram_accounts")
    assert ("POST", "1784/media") in chamadas and ("POST", "1784/media_publish") in chamadas
    assert instagram.HOST == "https://graph.facebook.com"
    print("descoberta de ID ok")


def test_calendario():
    est = {"postados": {}, "vistos": {}, "historico": [], "dicas": [], "festas": []}
    assert agenda.tipo_do_dia(est, date(2026, 12, 25))[0] == "festa"       # Natal (sexta)
    for dia in (21, 23, 28, 30):                                           # segunda e quarta: carro
        assert agenda.tipo_do_dia(est, date(2026, 12, dia))[0] == "veiculo"
    for dia in (22, 26, 29):                                               # terça e sábado: conteúdo
        assert agenda.tipo_do_dia(est, date(2026, 12, dia))[0] == "organico"
    assert agenda.tipo_do_dia(est, date(2026, 12, 13))[0] == "nada"        # domingo comum
    import organico
    quintas = [date(2027, 1, 7), date(2027, 1, 14)]                        # quinta: dica e mito se alternam
    assert {organico.formato_do_dia(q) for q in quintas} == {"dica", "mito"}
    q = next(q for q in quintas if organico.formato_do_dia(q) == "dica")
    assert agenda.tipo_do_dia(est, q)[0] == "dica"
    com_extra = {**est, "historico": [{"data": "2027-01-05", "tipo": "dica", "id": "fipe", "extra": True}]}
    t, c = agenda.tipo_do_dia({**com_extra, "historico": [{"data": q.isoformat(), "tipo": "dica"}]}, q)
    assert t == "organico" and c["formato"] == "mito"                      # já houve dica há pouco: vai mito
    t, f = agenda.tipo_do_dia(est, date(2027, 5, 9))                       # Dia das Mães (domingo)
    assert t == "festa" and f["tema"] == "maes"
    agenda.registrar_conteudo("festa", "natal-2026", est, "x")
    assert agenda.tipo_do_dia(est, date(2026, 12, 25))[0] == "veiculo"     # não repete o Natal

    import conteudo
    ids = []
    for _ in range(len(conteudo.DICAS) + 2):                               # rodízio completo e recomeço
        d = agenda.proxima_dica(est)
        ids.append(d["id"])
        agenda.registrar_conteudo("dica", d["id"], est, "x")
    assert len(set(ids[:len(conteudo.DICAS)])) == len(conteudo.DICAS)
    assert ids[len(conteudo.DICAS)] == conteudo.DICAS[0]["id"]
    print("calendario ok")


def test_organico():
    import organico as o
    import rodar
    from datetime import timedelta
    # nunca dois dias seguidos de carro em um ano inteiro
    est = {"postados": {}, "vistos": {}, "historico": [], "dicas": [], "festas": [], "stories": {}, "organicos": []}
    ontem, vistos = None, []
    for i in range(365):
        d = date(2026, 12, 23) + timedelta(days=i)
        tipo, c = agenda.tipo_do_dia(est, d)
        assert not (tipo == ontem == "veiculo"), d
        ontem = tipo
        if tipo == "organico":
            agenda.registrar_organico({**c, "carros": []}, est, "p", None, d)
            vistos.append((c["formato"], c["id"]))
        elif tipo in ("festa", "dica"):
            agenda.registrar_conteudo(tipo, c["id"], est, "p", d)
    assert {f for f, _ in vistos} == {"isso", "duelo", "mito", "preco", "humor"}
    for f, lista in o._LISTAS.items():                                     # usa a lista toda antes de repetir
        ids = [i for g, i in vistos if g == f][:len(lista)]
        assert len(ids) == len(set(ids)) == len({x["id"] for x in lista}) == len(lista), f

    # duelo: mesmo tipo, modelos diferentes, preço parecido, sem retidos nem repetidos
    est = {"postados": {}, "vistos": {}, "historico": [], "stories": {}, "organicos": []}
    d = date(2026, 12, 29)
    l = [carro(1, 90000), carro(2, 95000, modelo="STRADA"), carro(3, 50000, modelo="SAVEIRO"),
         carro(4, 92000, modelo="GOL"), carro(5, 91000)]
    par = o.escolher_duelo(l, est, d, {"5"})
    assert {v.id for v in par} == {"1", "2"}
    assert o.escolher_duelo(l, est, d, {"1", "5"}) is None
    est["organicos"] = [{"data": "2026-12-20", "formato": "duelo", "id": "duelo", "carros": ["1", "2"]}]
    assert o.escolher_duelo(l, est, d, {"5"}) is None
    # adivinhe o preço: prefere carro que já teve o post dele
    est["postados"] = {"3": {"data": "2026-12-01", "preco": 50000}}
    assert o.escolher_preco(l, est, d).id == "3"
    # sem carro (ou site fora do ar): posta um "isso ou aquilo", nunca fica sem post
    c, slides, leg, carros = o.montar(o.proximo("duelo", est), [], est, d)
    assert c["formato"] == "isso" and len(slides) == 1 and carros == []
    # todos os conteúdos fixos geram arte e legenda dentro do limite do Instagram
    for f, lista in o._LISTAS.items():
        for x in lista:
            _, slides, leg, _ = o.montar({**x, "formato": f}, [], est, d)
            assert slides and all(s.size == (1080, 1350) for s in slides) and len(leg) < 2200
    # registrar: conta como post do dia e guarda o carro do story
    rodar._registrar({"tipo": "organico", "formato": "isso", "id": "cor", "carros": [], "story_carro": "4"},
                     est, "p", "s")
    assert est["historico"][-1]["id"] == "isso:cor" and "4" in est["stories"]
    print("organico ok")


def test_pendencias():
    from datetime import datetime
    import pendencias as P
    import rodar
    brt = P.BRT
    est = {"postados": {}, "vistos": {}, "historico": [], "dicas": [], "festas": [],
           "extras_feitos": [], "stories": {}}
    progs = [{"id": "x1", "quando": "2026-12-08 14:00", "tipo": "dica", "dica": "fipe"},
             {"id": "x2", "quando": "2026-12-08 18:30", "tipo": "story_carro"}]
    t = lambda s: datetime.fromisoformat(s).replace(tzinfo=brt)
    assert not P.diario_pendente(est, t("2026-12-08 11:00"))                 # antes das 11h30
    assert P.diario_pendente(est, t("2026-12-08 11:37"))
    est["historico"].append({"data": "2026-12-08", "id": "1"})               # post do dia feito
    assert not P.diario_pendente(est, t("2026-12-08 15:00"))
    assert [p["id"] for p in P.extras_pendentes(est, progs, t("2026-12-08 13:59"))] == []
    assert [p["id"] for p in P.extras_pendentes(est, progs, t("2026-12-08 14:07"))] == ["x1"]
    assert [p["id"] for p in P.extras_pendentes(est, progs, t("2026-12-08 19:07"))] == ["x1", "x2"]
    assert [p["id"] for p in P.extras_pendentes(est, progs, t("2026-12-08 21:00"))] == ["x2"]  # x1: >6h
    # registrar um extra não conta como post do dia e não repete
    est2 = {"postados": {}, "vistos": {}, "historico": [], "dicas": [], "festas": [],
            "extras_feitos": [], "stories": {}}
    rodar._registrar({"tipo": "dica", "id": "fipe", "programado": "x1"}, est2, "p", "s")
    assert est2["extras_feitos"] == ["x1"] and est2["dicas"] == ["fipe"]
    assert P.diario_pendente(est2, t("2026-12-08 14:37"))
    assert [p["id"] for p in P.extras_pendentes(est2, progs, t("2026-12-08 19:07"))] == ["x2"]
    # story de carro: não repete o carro do feed de hoje nem o já escolhido
    est3 = {"postados": {"1": {"data": "2026-12-08", "preco": 1}}, "stories": {}}
    v = agenda.escolher_story([carro(1), carro(2)], est3, date(2026, 12, 8))
    assert v.id == "2"
    assert agenda.escolher_story([carro(1), carro(2)], est3, date(2026, 12, 8), {"2"}) is None
    print("pendencias ok")


if __name__ == "__main__":
    test_agenda()
    test_sem_foto()
    test_conferencia()
    test_api()
    test_calendario()
    test_organico()
    test_pendencias()
