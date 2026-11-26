from flask import Flask

from banco.conexao import criar_tabelas
from rotas.rotas_usuario import rotas_usuario
from rotas.rotas_documento import rotas_documento

# Cria o aplicativo Flask
app = Flask(__name__)

# Chave usada pelo Flask para proteger o login (sessão) do usuário.
# Em um sistema de verdade, essa chave seria secreta e difícil de adivinhar.
app.secret_key = "arquidoc-chave-do-tcc"

# Liga os grupos de rotas (Blueprints) ao aplicativo
app.register_blueprint(rotas_usuario)
app.register_blueprint(rotas_documento)

# Cria as tabelas do banco de dados (só cria se ainda não existirem)
criar_tabelas()

# Este bloco só roda quando executamos "python app.py"
if __name__ == "__main__":
    # debug=True: o servidor reinicia sozinho quando o código muda
    # e mostra erros detalhados no navegador (use só durante o desenvolvimento)
    app.run(host="0.0.0.0", port=5000, debug=False)
