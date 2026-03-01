# Deploy Simples e Privado - Render.com (GRATUITO)

Solução mais simples para você e sua esposa usar de forma privada e gratuita.

## Por que Render?

✅ **100% Gratuito** para uso pessoal  
✅ **App Privado** - Não aparece em listagens públicas  
✅ **Fácil de configurar** - 5 minutos  
✅ **Sem cartão de crédito** necessário  
⚠️ **Hiberna após 15min** de inatividade (mas acorda rápido)

## Passo a Passo (5 minutos)

### 1. Criar Conta no Render

1. Acesse https://render.com/
2. Clique em "Get Started for Free"
3. Faça login com GitHub (use a mesma conta do repositório)

### 2. Criar Novo Web Service

1. No dashboard, clique em "New +" → "Web Service"
2. Conecte seu repositório GitHub: `leandro-food/finance-tracker`
3. Render detectará automaticamente que é Python

### 3. Configurar o Deploy

Preencha os campos:

- **Name**: `finance-tracker` (ou qualquer nome)
- **Region**: Escolha mais próximo (ex: `Oregon (US West)`)
- **Branch**: `main`
- **Root Directory**: (deixe vazio)
- **Environment**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`

### 4. Configurar Senha (IMPORTANTE!)

1. Na seção "Environment Variables", clique em "Add Environment Variable"
2. Adicione:
   - **Key**: `APP_PASSWORD`
   - **Value**: Escolha uma senha (ex: `minhasenha123`)
3. Clique em "Save Changes"

### 5. Deploy!

1. Clique em "Create Web Service"
2. Render começará a fazer o build (leva 2-3 minutos)
3. Quando terminar, você terá uma URL privada como: `https://finance-tracker.onrender.com`

### 6. Acessar o App

1. Acesse a URL fornecida pelo Render
2. Digite a senha que você configurou
3. Pronto! Só você e sua esposa terão acesso (quem souber a senha)

## Configurar Senha Personalizada

A senha padrão é `finance123`, mas você deve mudar:

1. No Render, vá em "Environment" → "Environment Variables"
2. Edite `APP_PASSWORD` com uma senha forte
3. Render reiniciará o app automaticamente

## Privacidade

- ✅ O app **não aparece** em listagens públicas do Render
- ✅ Apenas quem tem a URL pode acessar
- ✅ A senha protege o acesso
- ✅ Você pode compartilhar a URL apenas com sua esposa

## Limitações do Plano Gratuito

- ⏰ **Hiberna após 15min** de inatividade
- ⏱️ **Primeira requisição** após hibernar pode levar 30-60 segundos
- 💾 **SQLite pode perder dados** se o container reiniciar (mas normalmente persiste)

## Dica: Evitar Hibernação

Se quiser que o app não durma, você pode:

1. Usar um serviço de "ping" gratuito (ex: UptimeRobot)
2. Configurar para fazer ping a cada 10 minutos
3. Isso mantém o app sempre acordado

## Backup dos Dados

Como o SQLite pode ser perdido, recomendo:

1. **Exportar dados periodicamente**: Use a funcionalidade de export do app
2. **Fazer backup manual**: Baixe o `finance.db` quando necessário
3. **Usar PostgreSQL** (se quiser, posso ajudar a configurar - Render oferece PostgreSQL gratuito também)

## Troubleshooting

### App não inicia
- Verifique os logs no Render (aba "Logs")
- Certifique-se de que `requirements.txt` está correto

### Erro de senha
- Verifique a variável `APP_PASSWORD` no Render
- A senha é case-sensitive

### App muito lento
- Primeira requisição após hibernar é lenta (normal)
- Considere usar serviço de ping para manter acordado

## Próximos Passos

1. ✅ Repositório já está no GitHub
2. ⏭️ Criar conta no Render
3. ⏭️ Fazer deploy (5 minutos)
4. ⏭️ Configurar senha
5. ⏭️ Compartilhar URL com sua esposa

**Total: Gratuito e funcionando em 5 minutos!** 🎉
