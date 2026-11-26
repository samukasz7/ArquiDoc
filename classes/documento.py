from datetime import date

from banco.conexao import conectar


def formatar_data(data_texto):
    """Transforma uma data do banco (2025-03-15) em data brasileira (15/03/2025)."""
    if not data_texto:  # vazio
        return "Não informada"

    ano, mes, dia = data_texto.split("-")
    return dia + "/" + mes + "/" + ano


class Documento:
    """Representa um documento guardado pelo usuário (nota fiscal, garantia, etc.)."""

    # Categorias disponíveis no sistema.
    # Esta lista pertence à classe: todos os documentos usam a mesma lista.
    categorias = [
        "Nota Fiscal",
        "Comprovante de Compra",
        "Garantia",
        "Manutenção",
        "Outros",
    ]

    def __init__(self, usuario_id, nome, categoria, descricao="", produto="",
                 data_compra="", data_fim_garantia="", id=None):
        self.id = id
        self.usuario_id = usuario_id
        self.nome = nome
        self.categoria = categoria
        self.descricao = descricao
        self.produto = produto
        self.data_compra = data_compra
        self.data_fim_garantia = data_fim_garantia

    # ------------------------------------------------------------
    # Métodos que trabalham só com os dados do próprio objeto
    # ------------------------------------------------------------

    def preencher(self, dados):
        """Copia os dados de um formulário para os atributos do objeto."""
        self.nome = dados["nome"].strip()
        self.categoria = dados["categoria"]
        self.descricao = dados["descricao"].strip()
        self.produto = dados["produto"].strip()
        self.data_compra = dados["data_compra"]
        self.data_fim_garantia = dados["data_fim_garantia"]

    def validar(self):
        """Confere os dados do documento.
        Devolve uma lista com as mensagens de erro (lista vazia = tudo certo)."""
        erros = []

        if self.nome == "":
            erros.append("Informe o nome do documento.")

        if self.categoria not in Documento.categorias:
            erros.append("Escolha uma categoria.")

        # As datas estão no formato AAAA-MM-DD, então podem ser comparadas como texto
        if self.data_compra != "" and self.data_fim_garantia != "":
            if self.data_fim_garantia < self.data_compra:
                erros.append("O fim da garantia não pode ser anterior à data da compra.")

        return erros

    def situacao_garantia(self):
        """Informa se a garantia ainda está valendo. Devolve um texto."""
        if not self.data_fim_garantia:  # vazio
            return "Sem garantia"

        hoje = date.today().isoformat()  # exemplo: "2025-03-15"

        if self.data_fim_garantia >= hoje:
            return "Em garantia"

        return "Garantia vencida"

    def data_compra_formatada(self):
        """Data da compra no formato dia/mês/ano."""
        return formatar_data(self.data_compra)

    def data_garantia_formatada(self):
        """Fim da garantia no formato dia/mês/ano."""
        return formatar_data(self.data_fim_garantia)

    # ------------------------------------------------------------
    # Métodos que conversam com o banco de dados
    # ------------------------------------------------------------

    def salvar(self):
        """Grava um documento novo no banco de dados (INSERT)."""
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            """
            INSERT INTO documentos
                (usuario_id, nome, categoria, descricao, produto,
                 data_compra, data_fim_garantia)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (self.usuario_id, self.nome, self.categoria, self.descricao,
             self.produto, self.data_compra, self.data_fim_garantia)
        )

        conexao.commit()
        self.id = cursor.lastrowid  # número que o banco deu ao documento novo
        conexao.close()

    def atualizar(self):
        """Altera no banco um documento que já existe (UPDATE)."""
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            """
            UPDATE documentos
            SET nome = ?, categoria = ?, descricao = ?, produto = ?,
                data_compra = ?, data_fim_garantia = ?
            WHERE id = ? AND usuario_id = ?
            """,
            (self.nome, self.categoria, self.descricao, self.produto,
             self.data_compra, self.data_fim_garantia, self.id, self.usuario_id)
        )

        conexao.commit()
        conexao.close()

    def excluir(self):
        """Apaga o documento do banco de dados (DELETE)."""
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            "DELETE FROM documentos WHERE id = ? AND usuario_id = ?",
            (self.id, self.usuario_id)
        )

        conexao.commit()
        conexao.close()

    # Os métodos abaixo são @staticmethod: pertencem à classe e são chamados
    # sem criar um objeto antes. Exemplo: Documento.listar(1)

    @staticmethod
    def buscar_por_id(documento_id, usuario_id):
        """Procura um documento pelo número (id).
        Só encontra se o documento for do usuário informado.
        Devolve um objeto Documento, ou None se não encontrar."""
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            "SELECT * FROM documentos WHERE id = ? AND usuario_id = ?",
            (documento_id, usuario_id)
        )
        linha = cursor.fetchone()
        conexao.close()

        if linha is None:
            return None

        return Documento.montar_documento(linha)

    @staticmethod
    def listar(usuario_id, categoria="", busca=""):
        """Devolve uma lista de objetos Documento do usuário (do mais novo para o mais antigo).

        Se 'categoria' for informada, mostra só essa categoria.
        Se 'busca' for informada, procura no nome do documento e no nome do produto."""
        comando = "SELECT * FROM documentos WHERE usuario_id = ?"
        valores = [usuario_id]

        # Vamos montando o comando SQL conforme os filtros escolhidos.
        # Os valores nunca entram direto no texto do comando: usamos "?" para eles.
        if categoria != "":
            comando = comando + " AND categoria = ?"
            valores.append(categoria)

        if busca != "":
            comando = comando + " AND (nome LIKE ? OR produto LIKE ?)"
            valores.append("%" + busca + "%")
            valores.append("%" + busca + "%")

        comando = comando + " ORDER BY id DESC"

        conexao = conectar()
        cursor = conexao.cursor()
        cursor.execute(comando, valores)
        linhas = cursor.fetchall()
        conexao.close()

        documentos = []
        for linha in linhas:
            documentos.append(Documento.montar_documento(linha))

        return documentos

    @staticmethod
    def contar_por_categoria(usuario_id):
        """Conta quantos documentos o usuário tem em cada categoria.
        Devolve um dicionário. Exemplo: {"Nota Fiscal": 3, "Garantia": 1, ...}"""
        conexao = conectar()
        cursor = conexao.cursor()

        cursor.execute(
            """
            SELECT categoria, COUNT(*) AS total
            FROM documentos
            WHERE usuario_id = ?
            GROUP BY categoria
            """,
            (usuario_id,)
        )
        linhas = cursor.fetchall()
        conexao.close()

        # Começa com zero em todas as categorias
        contagem = {}
        for categoria in Documento.categorias:
            contagem[categoria] = 0

        # Troca o zero pelo número real nas categorias que têm documentos
        for linha in linhas:
            contagem[linha["categoria"]] = linha["total"]

        return contagem

    @staticmethod
    def montar_documento(linha):
        """Transforma uma linha do banco de dados em um objeto Documento."""
        return Documento(
            id=linha["id"],
            usuario_id=linha["usuario_id"],
            nome=linha["nome"],
            categoria=linha["categoria"],
            descricao=linha["descricao"],
            produto=linha["produto"],
            data_compra=linha["data_compra"],
            data_fim_garantia=linha["data_fim_garantia"]
        )
