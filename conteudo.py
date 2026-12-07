"""Conteúdo fixo: dicas (rodízio) e datas comemorativas.

Para adicionar uma dica: copie um bloco de DICAS e edite.
Para adicionar uma data: inclua em `datas_festivas()`.
"""
from __future__ import annotations

from datetime import date, timedelta

from config import LOJA

RODAPE = (f"\n\n📲 WhatsApp {LOJA['whatsapp']}\n📍 {LOJA['endereco']}\n"
          "🌐 deltaveiculosbh.com.br")
TAGS_DICA = "#dicadelta #dicasautomotivas #seminovos #carrosbh #contagem #deltaveiculos"
TAGS_DATA = "#deltaveiculos #seminovosbh #contagem #belohorizonte"

# ---------------------------------------------------------------- DICAS
# Cada dica vira um carrossel: capa + 1 slide por item + slide final.
DICAS = [
    {
        "id": "documentacao",
        "titulo": "Documentação: não esqueça de checar!",
        "itens": [
            ("IPVA quitado", "Confira se não há débitos do ano atual nem de anos anteriores."),
            ("Licenciamento em dia", "O CRLV-e precisa estar válido para o carro circular."),
            ("Sem multas graves", "Multas pendentes podem travar a transferência."),
            ("Sem restrição judicial", "Consulte se não há bloqueio ou alienação no documento."),
            ("Histórico de leilão", "Carro de leilão vale menos e pode ter seguro mais caro."),
        ],
        "legenda": "📋 Antes de fechar negócio, confira a documentação! Aqui na Delta todos os "
                   "veículos passam por essa checagem antes de ir para o pátio.",
    },
    {
        "id": "financiamento",
        "titulo": "Vai financiar? Leia isso antes!",
        "itens": [
            ("Olhe o CET, não só a taxa", "O Custo Efetivo Total inclui tarifas, seguros e impostos."),
            ("Entrada maior, juros menores", "Quanto mais você dá de entrada, menos paga de juros."),
            ("Prazo com equilíbrio", "Prazos muito longos deixam a parcela leve, mas o total bem maior."),
            ("Parcela que cabe no bolso", "O ideal é não comprometer mais de 30% da renda."),
        ],
        "legenda": "💰 Financiamento bem feito é aquele que cabe no seu bolso até a última "
                   "parcela. A gente simula com vários bancos para achar a melhor condição pra você.",
    },
    {
        "id": "test-drive",
        "titulo": "O que observar no test drive",
        "itens": [
            ("Partida a frio", "Ligue o carro frio: barulhos estranhos aparecem mais nessa hora."),
            ("Câmbio", "As marchas devem entrar macias, sem trancos ou ruídos."),
            ("Freios e direção", "O carro não pode puxar para um lado ao frear ou soltar o volante."),
            ("Suspensão", "Passe por uma lombada devagar e escute: nada de batidas secas."),
            ("Painel", "Nenhuma luz de alerta deve ficar acesa depois da partida."),
        ],
        "legenda": "🚗 Test drive é a hora de conhecer o carro de verdade. Venha fazer o seu com "
                   "calma aqui na Delta!",
    },
    {
        "id": "troca",
        "titulo": "Como valorizar seu usado na troca",
        "itens": [
            ("Capriche na limpeza", "Carro limpo por dentro e por fora causa ótima primeira impressão."),
            ("Revisões em dia", "Manual e notas de revisão comprovam o cuidado com o carro."),
            ("Chave reserva", "A falta dela pode desvalorizar o veículo."),
            ("Pequenos reparos", "Lâmpadas, palhetas e arranhões leves custam pouco e fazem diferença."),
        ],
        "legenda": "🔄 Seu carro usado pode ser a entrada do próximo! Traga para avaliação na "
                   "Delta. A gente aceita seu usado na troca.",
    },
    {
        "id": "pneus",
        "titulo": "Pneus: quando trocar?",
        "itens": [
            ("Indicador TWI", "Quando a banda chega no TWI (1,6 mm), é hora de trocar."),
            ("Calibragem semanal", "Pneu murcho gasta mais combustível e desgasta mais rápido."),
            ("Bolhas e cortes", "Qualquer bolha na lateral é sinal de risco: troque o pneu."),
            ("Alinhamento e balanceamento", "Volante tremendo ou carro puxando? Faça o alinhamento."),
        ],
        "legenda": "🛞 Pneu em bom estado é segurança para você e para sua família. "
                   "Confira os seus hoje mesmo!",
    },
    {
        "id": "economia",
        "titulo": "5 hábitos para gastar menos combustível",
        "itens": [
            ("Pneus calibrados", "Calibragem certa reduz o esforço do motor."),
            ("Acelere com suavidade", "Arrancadas bruscas são as maiores vilãs do consumo."),
            ("Troque de marcha no tempo certo", "Rotação alta à toa é dinheiro jogado fora."),
            ("Peso extra no porta-malas", "Tire do carro o que você não usa no dia a dia."),
            ("Manutenção em dia", "Filtro de ar sujo e velas gastas aumentam o consumo."),
        ],
        "legenda": "⛽ Pequenos hábitos fazem grande diferença no fim do mês. Qual deles você "
                   "já pratica?",
    },
    {
        "id": "primeiro-carro",
        "titulo": "Primeiro carro? Comece por aqui",
        "itens": [
            ("Defina o orçamento total", "Inclua seguro, IPVA, combustível e manutenção, não só a parcela."),
            ("Escolha pelo seu uso", "Cidade, estrada ou trabalho? Cada uso pede um tipo de carro."),
            ("Peças e manutenção", "Modelos populares costumam ter peças mais baratas e fáceis."),
            ("Compre de quem tem procedência", "Loja com histórico dá mais segurança na compra."),
        ],
        "legenda": "🔑 O primeiro carro a gente nunca esquece! Conte com a Delta para fazer "
                   "essa escolha com segurança.",
    },
    {
        "id": "revisao",
        "titulo": "Comprou um seminovo? Faça isso primeiro",
        "itens": [
            ("Troque óleo e filtros", "Começar do zero garante que você sabe quando foi feito."),
            ("Confira a correia dentada", "Se não houver registro da troca, avalie com um mecânico."),
            ("Fluido de freio", "Deve ser trocado periodicamente, conforme o manual."),
            ("Transfira logo", "A transferência tem prazo: não deixe para depois."),
        ],
        "legenda": "🔧 Com esses cuidados, seu seminovo vai rodar tranquilo por muito tempo!",
    },
    {
        "id": "utilitario",
        "titulo": "Utilitário para o seu negócio: como escolher",
        "itens": [
            ("Capacidade de carga", "Calcule o peso e o volume que você transporta no dia a dia."),
            ("Diesel ou flex", "Diesel rende mais com carga e em longas distâncias."),
            ("Tipo de carroceria", "Baú, carroceria aberta ou furgão: cada operação pede um."),
            ("Custo por km", "Considere consumo, pneus e manutenção, não só o preço de compra."),
        ],
        "legenda": "🚚 Utilitário certo é ferramenta de trabalho que dá lucro. Temos vans, "
                   "picapes e caminhões leves no estoque, venha conhecer!",
    },
    {
        "id": "fipe",
        "titulo": "Tabela FIPE: como usar a seu favor",
        "itens": [
            ("É uma referência", "A FIPE mostra o preço médio de mercado, não o preço exato."),
            ("Estado do carro conta", "Km, conservação e opcionais mudam o valor real."),
            ("Abaixo da FIPE", "Pode ser uma ótima oportunidade, mas confira a procedência."),
            ("Use para negociar", "Na compra e na troca, a FIPE ajuda a ter um parâmetro justo."),
        ],
        "legenda": "📊 Saber usar a tabela FIPE te ajuda a fazer um negócio justo. Aqui na Delta "
                   "você encontra carros com ótimo custo-benefício!",
    },
    {
        "id": "viagem",
        "titulo": "Checklist antes de pegar a estrada",
        "itens": [
            ("Pneus e estepe", "Calibre todos, inclusive o estepe."),
            ("Óleo e água", "Confira o nível do óleo e do líquido de arrefecimento."),
            ("Luzes e palhetas", "Faróis, setas, luz de freio e palhetas funcionando."),
            ("Documentos", "CNH e CRLV-e em dia, de preferência no celular."),
            ("Descanse", "Pare a cada 2 horas: cansaço ao volante é perigoso."),
        ],
        "legenda": "🛣️ Viagem boa começa antes de sair de casa. Salve esse checklist e "
                   "compartilhe com quem vai pegar a estrada!",
    },
    {
        "id": "seguro",
        "titulo": "Seguro auto: o que pesa no preço",
        "itens": [
            ("Perfil do motorista", "Idade, tempo de habilitação e uso do carro mudam o valor."),
            ("Onde o carro dorme", "Garagem fechada costuma baratear o seguro."),
            ("Modelo do carro", "Carros muito visados têm seguro mais caro."),
            ("Bônus", "Sem sinistros, você acumula desconto na renovação."),
        ],
        "legenda": "🛡️ Antes de comprar, vale fazer uma cotação do seguro para saber o custo "
                   "total. A gente ajuda você a planejar!",
    },
]

# ---------------------------------------------------------------- DATAS
def _pascoa(ano: int) -> date:
    """Domingo de Páscoa (algoritmo de Meeus/Jones/Butcher)."""
    a, b, c = ano % 19, ano // 100, ano % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


def _n_domingo(ano: int, mes: int, n: int) -> date:
    d = date(ano, mes, 1)
    d += timedelta(days=(6 - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def _ultima_sexta_nov(ano: int) -> date:
    """Black Friday: sexta-feira depois da quarta quinta-feira de novembro."""
    d = date(ano, 11, 1)
    d += timedelta(days=(3 - d.weekday()) % 7)  # primeira quinta
    return d + timedelta(weeks=3, days=1)


def datas_festivas(ano: int) -> dict[date, dict]:
    p = _pascoa(ano)
    datas = {
        date(ano, 1, 1): ("ano-novo", "Feliz Ano Novo!", f"Que {ano} seja de muitas conquistas e novos caminhos.",
                          "✨ Feliz Ano Novo! Obrigado por mais um ano de confiança. Que {ano} venha cheio de "
                          "conquistas, e que o seu próximo carro esteja entre elas! 🚗🥂"),
        p - timedelta(days=47): ("carnaval", "Bom Carnaval!", "Curta com alegria e responsabilidade.",
                                 "🎉 Bom Carnaval! Se beber, não dirija. Combine a carona e curta com "
                                 "segurança. 🚗💛"),
        p: ("pascoa", "Feliz Páscoa!", "Renovação, união e muito chocolate para você e sua família.",
            "🐰 Feliz Páscoa! Que esse momento traga renovação e esperança para você e sua família."),
        date(ano, 4, 21): ("tiradentes", "Tiradentes", "Uma homenagem ao herói mineiro.",
                           "🇧🇷 21 de abril, Dia de Tiradentes: homenagem ao mineiro que é símbolo de "
                           "liberdade. Bom feriado!"),
        date(ano, 5, 1): ("trabalhador", "Dia do Trabalhador", "Nossa homenagem a quem faz acontecer todos os dias.",
                          "💪 Feliz Dia do Trabalhador! Nossa homenagem a todos que fazem o Brasil andar, "
                          "e a quem usa o carro como ferramenta de trabalho."),
        _n_domingo(ano, 5, 2): ("maes", "Feliz Dia das Mães!", "A quem sempre nos guiou pelo melhor caminho.",
                                "💐 Feliz Dia das Mães! A todas as mães que nos guiam pelo melhor caminho, "
                                "nosso carinho e gratidão."),
        date(ano, 7, 25): ("motorista", "Dia do Motorista", "Parabéns a quem leva a vida sobre rodas.",
                           "🚗 25 de julho, Dia do Motorista! Parabéns a todos que dirigem com "
                           "responsabilidade. Hoje é dia de vocês!"),
        _n_domingo(ano, 8, 2): ("pais", "Feliz Dia dos Pais!", "A quem nos ensinou a seguir em frente.",
                                "👨‍👧‍👦 Feliz Dia dos Pais! Aos pais que nos ensinaram a seguir em frente, "
                                "nossa homenagem."),
        date(ano, 8, 30): ("contagem", "Parabéns, Contagem!", "Orgulho de fazer parte da história da cidade.",
                           "🎂 Parabéns, Contagem! Orgulho de fazer parte da história da cidade há mais de "
                           f"{LOJA['anos_mercado']} anos."),
        date(ano, 9, 7): ("independencia", "Independência do Brasil", "Viva o Brasil!",
                          "🇧🇷 7 de setembro, Independência do Brasil. Bom feriado a todos!"),
        date(ano, 9, 15): ("cliente", "Dia do Cliente", "Obrigado por confiar na Delta!",
                           "💛 Hoje é Dia do Cliente! Obrigado a cada pessoa que confiou na Delta para "
                           "conquistar seu veículo. Vocês são a razão de tudo!"),
        date(ano, 10, 12): ("criancas", "Feliz Dia das Crianças!", "Que nunca falte alegria nessa viagem!",
                            "🎈 Feliz Dia das Crianças! Que a alegria dos pequenos acompanhe todas as "
                            "viagens em família."),
        _ultima_sexta_nov(ano): ("black-friday", "Black Friday Delta", "Condições especiais no nosso estoque!",
                                 "🖤 É Black Friday na Delta! Venha conferir as condições especiais do nosso "
                                 "estoque. Chame no WhatsApp e garanta o seu!"),
        date(ano, 12, 12): ("bh", "Parabéns, Belo Horizonte!", "Uma cidade que a gente ama.",
                            "🏙️ Parabéns, BH! Uma cidade que a gente ama e onde temos orgulho de "
                            "atender nossos clientes."),
        date(ano, 12, 25): ("natal", "Feliz Natal!", "Paz, amor e união para você e sua família.",
                            "🎄 Feliz Natal! Toda a equipe Delta deseja a você e sua família um Natal de "
                            "paz, amor e união. 🎁"),
        date(ano, 12, 31): ("reveillon", "Feliz {prox}!", "Obrigado por ter rodado com a gente este ano.",
                            "🥂 Último dia do ano! Obrigado por ter rodado com a gente em {ano}. Que {prox} "
                            "venha com muitas conquistas. Feliz Ano Novo!"),
    }
    out = {}
    for dia, (id_, titulo, msg, leg) in datas.items():
        fmt = {"ano": ano, "prox": ano + 1}
        titulo, msg, leg = titulo.format(**fmt), msg.format(**fmt), leg.format(**fmt)
        out[dia] = {"id": f"{id_}-{ano}", "tema": id_, "titulo": titulo, "mensagem": msg,
                    "legenda": f"{leg}{RODAPE}\n\n{TAGS_DATA}"}
    return out


def data_festiva(dia: date) -> dict | None:
    return datas_festivas(dia.year).get(dia)


def legenda_dica(dica: dict) -> str:
    pontos = "\n".join(f"✅ {t}: {d}" for t, d in dica["itens"])
    return f"💡 DICA DELTA: {dica['titulo']}\n\n{pontos}\n\n{dica['legenda']}{RODAPE}\n\n{TAGS_DICA}"
