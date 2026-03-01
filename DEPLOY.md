# Guia de Deploy - Streamlit Cloud

Este guia explica como fazer o deploy desta aplicação no Streamlit Cloud.

## Pré-requisitos

1. Conta no GitHub (gratuita)
2. Conta no Streamlit Cloud (gratuita) - https://share.streamlit.io/

## Passo a Passo

### 1. Preparar o Repositório Git

Se ainda não tiver um repositório Git:

```bash
# Inicializar repositório (se ainda não tiver)
git init

# Adicionar todos os arquivos
git add .

# Fazer commit inicial
git commit -m "Initial commit: Finance Transaction Tracker"

# Criar repositório no GitHub e conectar
# (você pode fazer isso pelo site do GitHub ou usar GitHub CLI)
```

### 2. Fazer Push para o GitHub

```bash
# Adicionar remote (substitua USERNAME e REPO_NAME)
git remote add origin https://github.com/USERNAME/REPO_NAME.git

# Fazer push
git branch -M main
git push -u origin main
```

### 3. Deploy no Streamlit Cloud

1. Acesse https://share.streamlit.io/
2. Faça login com sua conta GitHub
3. Clique em "New app"
4. Selecione:
   - **Repository**: Seu repositório
   - **Branch**: `main` (ou a branch que você usar)
   - **Main file path**: `app.py`
5. Clique em "Deploy"

### 4. Configurações Adicionais (Opcional)

O Streamlit Cloud permite configurar:
- **Secrets**: Para variáveis de ambiente sensíveis (se necessário no futuro)
- **Advanced settings**: Para configurações de recursos

## Observações Importantes

### ⚠️ Banco de Dados SQLite - LIMITAÇÕES IMPORTANTES

**PROBLEMA CRÍTICO**: O banco de dados SQLite (`finance.db`) no Streamlit Cloud tem limitações sérias:

1. **Dados não persistem**: O sistema de arquivos é efêmero. Quando o app:
   - Reinicia (após inatividade)
   - É atualizado (novo deploy)
   - É reiniciado pelo sistema
   
   **Todos os dados são perdidos!** 😱

2. **Uso pessoal/teste**: SQLite funciona para testar a aplicação, mas você precisará reimportar os CSVs toda vez que o app reiniciar.

3. **Soluções para produção**:

   **Opção 1: Supabase (Recomendado - Gratuito)**
   - PostgreSQL gratuito e confiável
   - 500MB de armazenamento gratuito
   - Fácil de configurar
   - Passo a passo: https://supabase.com/docs/guides/database

   **Opção 2: Turso (SQLite Distribuído)**
   - SQLite compatível, mas com persistência
   - Plano gratuito disponível
   - https://turso.tech/

   **Opção 3: Railway/PlanetScale**
   - PostgreSQL/MySQL gerenciado
   - Planos gratuitos disponíveis

### Como Migrar para PostgreSQL/Supabase

Se quiser persistência real, posso ajudar a migrar o código para usar PostgreSQL. Basta me avisar!

### Arquivos CSV

Os arquivos CSV que você tem localmente não serão enviados automaticamente. Você precisará:
- Fazer upload dos CSVs através da interface da aplicação
- Ou adicionar alguns CSVs de exemplo ao repositório (se quiser)

### Limitações do Plano Gratuito

- Apps podem "hibernar" após inatividade
- Recursos limitados de CPU/memória
- Banco de dados local pode ser perdido

## Alternativas de Deploy

Se preferir outras opções:

1. **Railway** (https://railway.app/)
   - Suporta Python/Streamlit
   - Oferece banco de dados PostgreSQL gratuito
   - Mais recursos que o plano gratuito do Streamlit Cloud

2. **Render** (https://render.com/)
   - Plano gratuito disponível
   - Suporta Streamlit
   - Pode hibernar após inatividade

3. **Heroku**
   - Requer plano pago (sem plano gratuito desde 2022)

## Troubleshooting

### App não inicia
- Verifique se `requirements.txt` está correto
- Verifique os logs no Streamlit Cloud
- Certifique-se de que `app.py` está na raiz do repositório

### Erro de importação
- Verifique se todas as dependências estão em `requirements.txt`
- Certifique-se de que os módulos locais (`database.py`, `csv_parser.py`, etc.) estão no repositório

### Banco de dados não persiste
- Isso é esperado com SQLite no Streamlit Cloud
- Considere migrar para um banco de dados remoto
