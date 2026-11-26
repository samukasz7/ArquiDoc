from werkzeug.security import generate_password_hash, check_password_hash

from banco.conexao import conectar


class Usuario:
    """Representa uma pessoa que usa o ArquiDoc."""

    def __init__(self, nome, email, senha_criptografada="", id=None):
        self.id = id
        self.nome = nome
        self.email = email
        self.senha_criptografada = senha_criptografada

    def definir_senha(self, senha_digitada):
        """Criptografa a senha digitada e guarda no objeto.
        A senha nunca é salva como texto puro no banco de dados."""
        self.senha_criptografada = generate_password_hash(
            senha_digitada, method="pbkdf2:sha256"
        )

    def conferir_senha(self, senha_digitada):
        """Confere se a senha digitada combina com a senha guardada.
        Devolve True ou False."""
        return check_password_hash(self.senha_criptografada, senha_digitada)

    def salvar(self):
        """Grava o usuário novo no banco de dados (INSERT)."""
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            "INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)",
            (self.nome, self.email, self.senha_criptografada)
        )

        conexao.commit()
        self.id = cursor.lastrowid  # número que o banco deu ao usuário novo
        conexao.close()

    # @staticmethod: método que pertence à classe e pode ser chamado
    # sem criar um objeto antes. Exemplo: Usuario.buscar_por_email("a@b.com")
    @staticmethod
    def buscar_por_email(email):
        """Procura um usuário pelo e-mail.
        Devolve um objeto Usuario, ou None se não encontrar."""
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
        linha = cursor.fetchone()
        conexao.close()

        if linha is None:
            return None

        return Usuario(
            nome=linha["nome"],
            email=linha["email"],
            senha_criptografada=linha["senha"],
            id=linha["id"]
        )
