# Como colocar o site no ar (GitHub + Supabase, tudo gratuito)

Você vai fazer 3 coisas: criar o banco dos recados (Supabase), criar o seu login master, e publicar o site (GitHub Pages).
As contas e senhas são só suas — nunca envie senhas por chat.

## 1. Banco de dados (Supabase)

1. Entre em https://supabase.com, clique em **Start your project** e crie a conta (pode usar o login do GitHub).
2. **New project** → nome `kalel`, crie uma senha do banco (guarde-a), região **South America (São Paulo)** → **Create**. Espere ~2 min.
3. No menu esquerdo: **SQL Editor** → **New query**. Abra o arquivo `supabase/setup.sql` deste projeto, troque as 2 ocorrências de `SEU-EMAIL@EXEMPLO.COM` pelo seu e-mail e cole tudo → **Run**.
4. **Authentication → Users → Add user → Create new user**: coloque o MESMO e-mail do passo 3, uma senha forte e marque **Auto Confirm User**. Esse é o seu login master.
5. **Authentication → Sign In / Providers** (ou "Providers" → Email): **desligue "Allow new users to sign up"**, para ninguém mais criar conta.
6. **Project Settings → API Keys** (ou "Data API"): copie a **Project URL** e a chave **publishable** (ou "anon public"). Essas duas são públicas e podem ir para o `js/config.js`.
   Nunca use a chave `service_role`/`secret`.

## 2. Publicar no GitHub Pages

1. Crie a conta em https://github.com. Crie um repositório **público** (ex.: `cha-kalel`).
   (GitHub Pages grátis exige repositório público. Os recados NÃO ficam no GitHub, ficam no Supabase, protegidos.)
2. Envie os arquivos desta pasta para o repositório.
3. No repositório: **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: `main` / `(root)` → Save**.
4. Em ~1 minuto o site estará em `https://SEU-USUARIO.github.io/cha-kalel/`.

## 3. Ver os recados (painel master)

Acesse `https://SEU-USUARIO.github.io/cha-kalel/admin.html`, entre com o e-mail e a senha do passo 1.4.
Os recados aparecem agrupados por pessoa, com busca, opção de apagar e botão **Baixar planilha (CSV)**.
O endereço `admin.html` não aparece no site nem nos buscadores, mas guarde-o. Quem não é o master, mesmo sabendo o endereço, não consegue ler nada: quem barra é o banco.

## Como a segurança funciona

- Qualquer convidado pode **enviar** um recado (limite de 30 letras no nome e 280 no recado).
- Só o seu e-mail consegue **ler** e **apagar** (regras do arquivo `supabase/setup.sql`).
- O site tem um campo-isca e um intervalo de 15 segundos entre envios para atrapalhar robôs.
