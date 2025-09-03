# PDV Restaurante (FastAPI + PostgreSQL)

## Funcionalidades
- Cadastro de clientes, mesas e produtos
- Registro de pedidos vinculados a mesas/clientes
- Relatórios filtrados por cliente e intervalo de datas
- Exportação de relatórios para CSV
- Painel Admin para limpar dados (com senha)

## Rodar localmente
```bash
pip install -r requirements.txt
export DATABASE_URL="sqlite:///./pdv.db"  # ou use PostgreSQL
export ADMIN_PASSWORD="admin"
uvicorn app.main:app --reload
```

## Deploy no Render
- Crie banco PostgreSQL no Render e copie DATABASE_URL
- Configure Web Service:
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `bash start.sh`
- Variáveis de ambiente:
  - `DATABASE_URL`
  - `ADMIN_PASSWORD`
