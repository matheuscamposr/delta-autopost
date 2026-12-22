# Robô de posts da Delta Veículos: guia de configuração

Depois de configurado, o robô roda sozinho **todo dia às 11h30** e decide o conteúdo:

| Dia | O que posta |
|---|---|
| Data comemorativa | Post + Story de comemoração (tem prioridade, inclusive no domingo) |
| Segunda, quarta e sexta | **Carro do estoque** (carrossel + Story) |
| Terça | **Isso ou aquilo** / **Qual você levaria?** (dois carros do estoque), uma semana cada |
| Quinta | **Mito ou verdade** / **Dica Delta**, uma semana cada |
| Sábado | **Quanto você acha que custa?** (carro do estoque) / **humor** para marcar os amigos, uma semana cada |
| Domingo | Nada, a não ser data comemorativa |

**Datas incluídas:** Ano Novo, Carnaval, Páscoa, Tiradentes, Dia do Trabalhador, Dia das Mães, Dia do Motorista (25/7), Dia dos Pais, aniversário de Contagem (30/8), Independência, Dia do Cliente (15/9), Dia das Crianças, aniversário de BH (12/12), Natal e Réveillon (31/12). As datas móveis (Carnaval, Páscoa, Dia das Mães/Pais) são calculadas sozinhas todo ano.

Na terça, quinta e sábado, o Story mostra um carro do estoque, para a vitrine não parar.

Para ver a programação dos próximos dias: `python rodar.py calendario 30`.

**Como o robô acorda:** a cada 30 minutos, das 10h07 às 20h37. Em cada vez ele confere se há algo na hora (o post do dia, a partir das 11h30, e os extras programados); se não houver, termina em segundos. Assim, mesmo que o GitHub atrase ou pule um horário, o próximo resolve, e nunca sai post do dia em dobro.

**Posts extras com horário marcado** ficam em `programados.json` (edite pelo GitHub, no lápis ✏️):

```json
[
  {"id": "dica-fipe-08-12", "quando": "2026-12-08 14:00", "tipo": "dica", "dica": "fipe"},
  {"id": "story-carro-08-12", "quando": "2026-12-08 15:30", "tipo": "story_carro"},
  {"id": "story-dica-08-12", "quando": "2026-12-08 17:00", "tipo": "story_dica", "dica": "economia"}
]
```

- `id`: um nome único (não repita). `quando`: data e hora de Brasília.
- `tipo`: `dica` (carrossel + story), `story_dica` (só story) ou `story_carro` (story de um carro do estoque escolhido pelo robô).
- Ids das dicas: documentacao, financiamento, test-drive, troca, pneus, economia, primeiro-carro, revisao, utilitario, fipe, viagem, seguro.
- Sai na primeira vez que o robô acordar depois do horário (até 30 min depois, normalmente). Se passar 6 horas sem conseguir, é descartado.

Nos dias de carro, o robô:

1. Lê o estoque do site deltaveiculosbh.com.br.
2. Escolhe o carro do dia, nesta ordem:
   - **novidade** no estoque (selo "NOVIDADE");
   - carro cujo preço **baixou** (selo "BAIXOU O PREÇO");
   - carro ainda **nunca postado**;
   - **repostagem** de quem foi postado há mais de 30 dias.
3. Gera o carrossel (capa, até 6 fotos e slide de WhatsApp), o Story e a legenda.
4. Publica o carrossel no feed e a arte no Story.
5. Guarda o histórico para não repetir carro.

Também ficam de fora automaticamente:
- carros vendidos (somem do site);
- caminhões acima de R$ 200 mil (dá para ajustar em `agenda.py`, no `PRECO_MAX`);
- carros com menos de 3 fotos reais no site;
- carros com **cadastro suspeito**: km absurdo para o ano, km ou outro dado faltando, preço fora do normal ou que caiu mais de 40%.

Quando um carro fica retido, o robô posta outro e abre um aviso na aba **Issues** do repositório (o GitHub manda por e-mail). Corrigiu no site, ele volta sozinho. Se o dado estiver certo mesmo, coloque o ID do carro em `liberados.json`, por exemplo `["1234567"]`. Os limites ficam em `conferencia.py`.

Configurar leva uns 30 a 40 minutos e é feito **uma vez só**.

> **Atualização (dez/2026):** a Meta tirou a opção "API com login do Instagram". O caminho agora é a **"API com login unificado"**, e este guia já segue ele. Vantagens: não precisa de Página do Facebook e o token pode ser configurado para **nunca expirar**.

---

## Parte 1: Instagram profissional e dentro do portfólio da empresa (10 min)

**1.1 Conta profissional.** No celular, logado no @deltaveiculosbh:
1. Vá em **Perfil → ☰ → Configurações → Tipo de conta e ferramentas**.
2. Se aparecer "Mudar para conta profissional", toque e escolha **Empresa**, categoria "Concessionária de automóveis".
3. Se aparecer "Mudar para conta pessoal", ela já é profissional e não precisa fazer nada.

**1.2 Instagram no portfólio empresarial.** O login unificado exige que o app e o Instagram estejam no **mesmo portfólio empresarial** da Meta:
1. Acesse **business.facebook.com → Configurações** (ícone de engrenagem).
2. Confira no topo se o portfólio selecionado é o da agência ou o da Delta, o mesmo dono do app "Delta Autopost".
3. Em **Contas → Contas do Instagram**, veja se o @deltaveiculosbh está na lista. Se não estiver, clique em **Adicionar** e entre com o login do Instagram da Delta.
4. Em **Contas → Apps**, confira se o app "Delta Autopost" aparece. Se não aparecer, em **developers.facebook.com → seu app → Configurações do app → Básico**, ligue o app ao portfólio no campo "Portfólio empresarial".

> Não é preciso Página do Facebook.

## Parte 2: Configuração no painel da Meta e token (15 min)

Se o app ainda não existir: em **developers.facebook.com → Meus apps → Criar app**, dê o nome "Delta Autopost" e escolha o caso de uso **"Gerenciar mensagens e conteúdo no Instagram"**.

**2.1 Criar a configuração**
1. No painel do app, vá em **Casos de uso → API do Instagram → Personalizar**.
2. No menu da esquerda, abra **"Configuração da API com login unificado"**. Não use a opção "com login do Facebook", que está obsoleta.
3. Na seção **"1. Configure seu app"**, clique em **"Criar nova configuração"** e mantenha o padrão:
   - **Token de acesso:** Token de acesso do usuário do sistema (SUAT)
   - **Expiração:** Nunca
   - **Ativos:** marque o **Instagram da Delta**. A conta de anúncios é opcional e pode pular.
   - **Permissões:** mantenha as sugeridas. O robô precisa de `instagram_basic` e `instagram_content_publish`.
4. Salve. O campo **"URL de redirecionamento"** pode ficar **vazio**, porque o robô não usa.

**2.2 Liberar a conta da Delta como testadora**
1. Na mesma página, procure a seção **"Gerar tokens de acesso"** e adicione o **@deltaveiculosbh** como **Testador do Instagram**.
   - Se não houver botão ali, vá no menu lateral em **Funções do app → Funções → Adicionar pessoas → Testador do Instagram** e digite `deltaveiculosbh`.
2. Abra o **Instagram pelo navegador do computador** (instagram.com), logado na Delta.
3. Vá em **Configurações → Apps e sites → Convites de testador** e **aceite** o convite do "Delta Autopost".

**2.3 Gerar o token**
1. Volte ao painel, na seção **"Gerar tokens de acesso"**, e clique em **"Gerar token"** ao lado da conta da Delta.
2. ⚠️ **O token aparece uma vez só.** Copie e cole na hora no GitHub (Parte 3, passo 4), ou num bloco de notas temporário.
3. **Não envie o token por chat ou e-mail**: ele funciona como a senha da conta.

> Como o app só publica na conta da própria empresa, o "Acesso padrão" que vem com a configuração é suficiente. Não precisa de revisão da Meta.

## Parte 3: GitHub, a nuvem gratuita onde o robô roda (10 min)

1. Crie uma conta em **github.com**, se ainda não tiver.
2. Crie um repositório **público** chamado `delta-autopost`.
   - *Por que público?* O Instagram precisa baixar as imagens de um endereço aberto. As imagens são posts públicos de qualquer forma. O token **não fica visível**, porque vai em "Secrets", que é criptografado.
3. Envie para o repositório todos os arquivos da pasta `delta-autopost`. Pelo site: **Add file → Upload files**, arrastando a pasta inteira, incluindo `.github`.
4. Em **Settings → Secrets and variables → Actions → New repository secret**, crie:

| Nome | Valor | Obrigatório? |
|---|---|---|
| `IG_ACCESS_TOKEN` | o token da Parte 2.3 | **Sim** |
| `IG_USER_ID` | ID da conta do Instagram | Não: o robô descobre sozinho pelo token |
| `ANTHROPIC_API_KEY` | chave da API do Claude, para legendas mais criativas (console.anthropic.com) | Não: sem ela, usa a legenda modelo |

## Parte 4: Testar

1. **Conexão:** em **Actions → "Verificar conexão com o Instagram" → Run workflow**. Ao final, abra a execução e confira se aparece:
   ```
   Token OK. Contas do Instagram liberadas: 1
     @deltaveiculosbh  ID: 1784...
   ```
   Se aparecer mais de uma conta, copie o ID da Delta e crie o segredo `IG_USER_ID` com ele.
2. **Simulação:** em **Actions → "Postar no Instagram" → Run workflow**, marque **"Só simular"** e rode. Ao final, em "Artifacts", baixe o post gerado e confira as artes.
3. **Para valer:** rode de novo **sem** marcar "Só simular". O post vai para o Instagram.

Pronto. A partir daí o robô posta sozinho todo dia, e toda segunda de manhã confere se a conexão continua funcionando. Se parar, o GitHub manda um e-mail.

---

## Ajustes comuns

| Quero mudar... | Onde |
|---|---|
| Horário | `.github/workflows/postar.yml`, linha `cron` (horário em UTC: Brasília + 3h) |
| Dias de cada conteúdo | `organico.py` → `SEMANA` (0 = segunda … 6 = domingo) |
| Dia de descanso | `agenda.py` → `DIAS_DESCANSO` |
| Criar enquete, mito ou humor novo | `organico.py` → listas `ISSO`, `MITOS` e `HUMOR` |
| Textos das dicas, criar novas | `conteudo.py` → lista `DICAS` |
| Datas comemorativas e mensagens | `conteudo.py` → `datas_festivas()` |
| Cores de cada data (ex.: Natal vermelho) | `arte_conteudo.py` → `TEMAS` |
| Telefone, endereço, hashtags | `config.py` |
| Cores e layout das artes | `config.py` (cores) e `arte.py` (layout) |
| Preço máximo dos posts automáticos | `agenda.py` → `PRECO_MAX` |
| Intervalo para repostar | `agenda.py` → `DIAS_REPOST` |
| Pausar o robô | Actions → "Postar no Instagram" → ⋯ → **Disable workflow** |

## Se algo der errado
- **Actions mostra erro vermelho:** clique na execução e veja o passo que falhou. O GitHub também avisa por e-mail.
- **"Invalid OAuth access token" ou token parou de funcionar:** isso acontece se o app sair do portfólio ou se o Instagram mudar de portfólio. Gere outro token (Parte 2.3) e atualize o segredo `IG_ACCESS_TOKEN`.
- **"Contas do Instagram liberadas: 0":** a conta não foi marcada nos ativos da configuração (Parte 2.1, passo 3) ou não está no mesmo portfólio do app (Parte 1.2).
- **Não aparece "Convites de testador" no Instagram:** use o Instagram pelo **navegador do computador**. No celular essa opção às vezes não aparece.
- **Erro de permissão ao publicar:** confira se `instagram_content_publish` está nas permissões da configuração (Parte 2.1).
- **Site da loja mudou de layout:** o leitor do estoque (`estoque.py`) pode precisar de ajuste.
