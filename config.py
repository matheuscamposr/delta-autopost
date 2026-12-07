"""Configurações da loja e da identidade visual."""

LOJA = {
    "nome": "Delta Veículos",
    "instagram": "@deltaveiculosbh",
    "site": "https://deltaveiculosbh.com.br",
    "whatsapp": "(31) 99812-5528",
    "whatsapp_link": "https://wa.me/5531998125528",
    "telefone": "(31) 3376-1282",
    "endereco": "BR-040, 3320 - Morada Nova, Contagem/MG",
    "anos_mercado": "25",
    "logo_url": "https://static.autocerto.com/ImagensSite/3010/logo.png",
}

# Cores tiradas dos posts atuais da Delta
CORES = {
    "azul": (13, 42, 110),        # azul escuro principal
    "azul_medio": (24, 72, 170),
    "amarelo": (255, 196, 0),     # destaque / preço
    "branco": (255, 255, 255),
    "cinza_claro": (238, 242, 248),
    "texto": (20, 28, 45),
}

# Formato retrato 4:5, o que ocupa mais espaço no feed
ARTE_LARGURA = 1080
ARTE_ALTURA = 1350

# Hashtags fixas + locais
HASHTAGS_BASE = [
    "#deltaveiculos", "#seminovos", "#seminovosbh", "#carrosbh",
    "#contagem", "#belohorizonte", "#carrosusados", "#financiamento",
]

USER_AGENT = "Mozilla/5.0 (compatible; DeltaAutopost/1.0)"
