# Despertador externo (plano B)

Use só se o agendamento do próprio GitHub não disparar. O cron-job.org (grátis) chama o robô
a cada 30 minutos, no horário exato. O robô continua igual: em cada chamada ele vê se há algo
para postar e, se não houver, termina em segundos. Ele nunca posta em dobro, então o agendamento do GitHub e o
despertador podem funcionar juntos.

## 1. Chave de acesso no GitHub (você faz, ~3 min)

1. GitHub → foto do perfil → **Settings** → **Developer settings** → **Personal access tokens**
   → **Fine-grained tokens** → **Generate new token**.
2. Nome: `despertador-delta`. Expiração: **366 dias**, o máximo; anote para renovar.
3. **Repository access** → *Only select repositories* → `delta-autopost`.
4. **Permissions** → *Repository permissions* → **Actions: Read and write**. Deixe todo o resto sem acesso.
5. **Generate token** e copie. Essa chave só consegue acionar o robô desse repositório.
   Não cole a chave aqui no chat.

## 2. Tarefa no cron-job.org (você faz, ~3 min)

1. Crie uma conta grátis em cron-job.org e clique em **Create cronjob**.
2. Title: `Robô Delta`.
   URL: `https://api.github.com/repos/matheuscamposr/delta-autopost/actions/workflows/postar.yml/dispatches`
3. Schedule: *Custom*. Minutos `7,37`. Horas `10-20`. Fuso **America/Sao_Paulo**.
4. Aba **Advanced**:
   - Request method: **POST**
   - Headers:
     - `Authorization`: `Bearer <cole a chave aqui>`
     - `Accept`: `application/vnd.github+json`
     - `X-GitHub-Api-Version`: `2022-11-28`
   - Request body: `{"ref":"main"}`
5. Salve e use **Test run**. A resposta esperada é **204**, e uma execução "Manually run" aparece
   na aba Actions. Se não houver nada pendente, ela termina em uns 15 segundos, sem postar.
