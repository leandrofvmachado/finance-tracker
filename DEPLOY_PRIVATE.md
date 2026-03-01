# Guia de Deploy PRIVADO - Railway (Recomendado)

Este guia explica como fazer o deploy desta aplicação de forma **PRIVADA** usando Railway.

## Por que Railway?

✅ **Apps privados** - Seu app não será público
✅ **Plano gratuito generoso** - $5 de crédito grátis por mês
✅ **PostgreSQL gratuito** - Banco de dados persistente incluído
✅ **Fácil configuração** - Deploy em minutos
✅ **Sem hibernação** - App fica sempre disponível (dentro do limite de créditos)

## Pré-requisitos

1. Conta no GitHub (gratuita)
2. Conta no Railway (gratuita) - https://railway.app/

## Passo a Passo

### 1. Repositório no GitHub

O repositório já está criado: https://github.com/leandro-food/finance-tracker

### 2. Criar Conta no Railway

1. Acesse https://railway.app/
2. Clique em "Login" e faça login com GitHub
3. Aceite as permissões

### 3. Criar Novo Projeto

1. No dashboard do Railway, clique em "New Project"
2. Selecione "Deploy from GitHub repo"
3. Escolha o repositório `finance-tracker`
4. Railway detectará automaticamente que é um app Python

### 4. Configurar o Deploy

Railway vai:
- Detectar automaticamente que é um app Streamlit
- Instalar dependências do `requirements.txt`
- Fazer deploy automaticamente

### 5. Configurar Variáveis de Ambiente (Opcional)

Se quiser usar PostgreSQL (recomendado para persistência):

1. No projeto Railway, clique em "New" → "Database" → "PostgreSQL"
2. Railway criará um banco PostgreSQL automaticamente
3. As credenciais estarão disponíveis em "Variables"
4. Você pode usar essas variáveis para migrar de SQLite para PostgreSQL (se quiser)

### 6. Tornar o App Privado

Por padrão, o Railway cria apps privados. Mas para garantir:

1. No projeto, vá em "Settings"
2. Verifique que não há domínio público configurado
3. O app só será acessível através do domínio Railway (ex: `finance-tracker-production.up.railway.app`)
4. Você pode adicionar autenticação adicional se quiser (opcional)

### 7. Acessar o App

1. Após o deploy, Railway gerará uma URL privada
2. A URL será algo como: `https://finance-tracker-production.up.railway.app`
3. Apenas você (e quem você compartilhar a URL) terá acesso

## Configuração de Banco de Dados

### Opção 1: Continuar com SQLite (Simples, mas dados podem ser perdidos)

O SQLite funcionará, mas os dados podem ser perdidos se o container reiniciar. Para desenvolvimento/teste, está ok.

### Opção 2: Usar PostgreSQL (Recomendado - Dados Persistem)

1. No Railway, adicione um serviço "PostgreSQL"
2. As credenciais estarão em variáveis de ambiente automaticamente
3. Posso ajudar a migrar o código para usar PostgreSQL se quiser

## Monitoramento e Logs

- **Logs**: Clique em "View Logs" no projeto Railway
- **Métricas**: Railway mostra uso de CPU, memória e rede
- **Deploys**: Cada push para o GitHub faz deploy automático

## Custos

- **Plano gratuito**: $5 de crédito grátis por mês
- **App Streamlit**: ~$0.50-1.00/mês (dependendo do uso)
- **PostgreSQL**: ~$0.50-1.00/mês (se usar)
- **Total estimado**: $1-2/mês (dentro do crédito gratuito para uso pessoal)

## Alternativa: Render.com

Se preferir Render.com (também permite apps privados):

1. Acesse https://render.com/
2. Crie uma conta
3. "New" → "Web Service"
4. Conecte o repositório GitHub
5. Configure:
   - **Name**: finance-tracker
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
6. O app será privado por padrão

**Nota**: Render pode hibernar após 15 minutos de inatividade no plano gratuito.

## Troubleshooting

### App não inicia
- Verifique os logs no Railway
- Certifique-se de que `requirements.txt` está correto
- Verifique se a porta está configurada corretamente (`$PORT`)

### Erro de porta
- Railway usa a variável `$PORT` automaticamente
- O `Procfile` já está configurado corretamente

### Banco de dados não persiste (SQLite)
- Isso é esperado com SQLite em containers
- Considere migrar para PostgreSQL (Railway oferece gratuito)

## Próximos Passos

1. ✅ Repositório já está no GitHub
2. ⏭️ Criar conta no Railway
3. ⏭️ Fazer deploy
4. ⏭️ (Opcional) Adicionar PostgreSQL para persistência

Quer que eu ajude com algum passo específico?
