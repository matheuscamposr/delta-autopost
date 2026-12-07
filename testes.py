"""Testes sem internet: agenda e sequência de chamadas da API (simulada)."""
from datetime import date
from unittest import mock

import agenda
import instagram
from estoque import Veiculo


def carro(id, preco=50000):
    return Veiculo(id=str(id), marca="FIAT", modelo="TORO", versao="X", ano="2020/2020", km="1",
                   cambio="Manual", combustivel="Flex", cor="Azul", preco=preco,
                   url="u", foto_capa="f.jpg")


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
    assert agenda.tipo_do_dia(est, date(2026, 12, 9))[0] == "dica"         # quarta (semana par)
    assert agenda.tipo_do_dia(est, date(2026, 12, 16))[0] == "veiculo"     # quarta seguinte: carro
    assert agenda.tipo_do_dia(est, date(2026, 12, 13))[0] == "nada"        # domingo comum
    assert agenda.tipo_do_dia(est, date(2026, 12, 8))[0] == "veiculo"      # terça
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


if __name__ == "__main__":
    test_agenda()
    test_api()
    test_calendario()
