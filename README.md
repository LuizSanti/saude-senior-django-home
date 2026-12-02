# Saúde Sênior — Tela Início (Django)

Projeto Django estruturado para a entrega individual da tela **Início (Home)** do Projeto Integrador **Saúde Sênior**.

## Como executar

1. Crie e ative o ambiente virtual:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/Mac:
   source .venv/bin/activate
   ```
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Inicie o servidor (já acompanha um banco `db.sqlite3` populado com dados de exemplo prontos para visualização):
   ```bash
   python manage.py runserver
   ```
4. Acesse no navegador: `http://127.0.0.1:8000/`

## Usando com o PostgreSQL original do projeto (`db/schema.sql`)

Defina as variáveis de ambiente antes de rodar:
```bash
export DB_ENGINE=django.db.backends.postgresql
export DB_NAME=saude_recife
export DB_USER=postgres
export DB_PASSWORD=sua_senha
export DB_HOST=localhost
export DB_PORT=5432
```
