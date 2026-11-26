import os
import sqlite3

# Descobre a pasta onde este arquivo está e guarda o banco nela.
# Assim o arquivo arquidoc.db sempre fica no mesmo lugar,
# não importa de qual pasta o programa foi executado.
PASTA_DO_BANCO = os.path.dirname(os.path.abspath(__file__))
CAMINHO_DO_BANCO = os.path.join(PASTA_DO_BANCO, "arquidoc.db")


def conectar():
    """Abre a conexão com o banco SQLite e devolve essa conexão."""
    conexao = sqlite3.connect(CAMINHO_DO_BANCO)

    # Permite pegar as colunas pelo nome (linha["nome"]) em vez da posição (linha[0])
    conexao.row_factory = sqlite3.Row

    # Ativa a verificação do relacionamento entre as tabelas (chave estrangeira)
    conexao.execute("PRAGMA foreign_keys = ON")

    return conexao


def criar_tabelas():
    """Cria as tabelas do sistema, caso ainda não existam."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            nome TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descricao TEXT,
            produto TEXT,
            data_compra TEXT,
            data_fim_garantia TEXT,
            FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
        )
    """)

    conexao.commit()
    conexao.close()
