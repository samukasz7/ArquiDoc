# ArquiDoc

Sistema desenvolvido para organizar documentos, notas fiscais, comprovantes e garantias.

## Tecnologias utilizadas

- Python
- Flask
- SQLite
- HTML
- CSS
- Docker

## Como executar com Docker

1. Instale o Docker Desktop.
2. Abra o terminal na pasta do projeto.
3. Execute:

```bash
docker compose up -d --build
```

4. Acesse no navegador:

http://localhost:8080

## Como parar o sistema

```bash
docker compose down
```

## Estrutura do projeto

- `app.py`: arquivo principal da aplicação.
- `banco/`: conexão e criação das tabelas SQLite.
- `classes/`: classes do sistema.
- `rotas/`: rotas da aplicação Flask.
- `templates/`: páginas HTML.
- `static/`: arquivos CSS.

## Banco de dados

O projeto utiliza SQLite. O arquivo do banco é criado automaticamente na pasta `banco` quando a aplicação inicia.