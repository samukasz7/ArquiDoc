from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from classes.documento import Documento

rotas_documento = Blueprint("documento", __name__)


@rotas_documento.before_request
def verificar_login():
    """Roda antes de QUALQUER rota deste arquivo.

    Se o usuário não estiver logado, ele é enviado para a tela de login.
    Se estiver logado, a função não devolve nada e a rota segue normalmente."""
    if "usuario_id" not in session:
        return redirect(url_for("usuario.login"))


@rotas_documento.route("/")
def inicio():
    """Página inicial: categorias e documentos recentes."""
    usuario_id = session["usuario_id"]

    documentos = Documento.listar(usuario_id)
    recentes = documentos[:5]  # os 5 primeiros (a lista já vem do mais novo para o mais antigo)
    contagem = Documento.contar_por_categoria(usuario_id)

    return render_template(
        "inicio.html",
        total=len(documentos),
        recentes=recentes,
        contagem=contagem
    )


@rotas_documento.route("/documentos")
def listar():
    """Lista os documentos. Aceita filtro de categoria e busca pela URL.
    Exemplo: /documentos?categoria=Garantia&busca=geladeira"""
    categoria = request.args.get("categoria", "")
    busca = request.args.get("busca", "").strip()

    documentos = Documento.listar(session["usuario_id"], categoria, busca)

    return render_template(
        "documentos.html",
        documentos=documentos,
        categorias=Documento.categorias,
        categoria_escolhida=categoria,
        busca=busca
    )


@rotas_documento.route("/documentos/novo", methods=["GET", "POST"])
def novo():
    """GET: mostra o formulário vazio. POST: cadastra o documento."""
    documento = Documento(usuario_id=session["usuario_id"], nome="", categoria="")

    if request.method == "POST":
        documento.preencher(request.form)
        erros = documento.validar()

        if len(erros) == 0:
            documento.salvar()
            flash("Documento cadastrado.", "sucesso")
            return redirect(url_for("documento.listar"))

        for erro in erros:
            flash(erro, "erro")

    return render_template(
        "formulario_documento.html",
        documento=documento,
        categorias=Documento.categorias
    )


@rotas_documento.route("/documentos/<int:documento_id>")
def detalhes(documento_id):
    """Mostra todas as informações de um documento."""
    documento = Documento.buscar_por_id(documento_id, session["usuario_id"])

    if documento is None:
        flash("Não encontramos esse documento.", "erro")
        return redirect(url_for("documento.listar"))

    return render_template("detalhes_documento.html", documento=documento)


@rotas_documento.route("/documentos/<int:documento_id>/editar", methods=["GET", "POST"])
def editar(documento_id):
    """GET: mostra o formulário já preenchido. POST: salva as alterações."""
    documento = Documento.buscar_por_id(documento_id, session["usuario_id"])

    if documento is None:
        flash("Não encontramos esse documento.", "erro")
        return redirect(url_for("documento.listar"))

    if request.method == "POST":
        documento.preencher(request.form)
        erros = documento.validar()

        if len(erros) == 0:
            documento.atualizar()
            flash("Alterações salvas.", "sucesso")
            return redirect(url_for("documento.detalhes", documento_id=documento.id))

        for erro in erros:
            flash(erro, "erro")

    return render_template(
        "formulario_documento.html",
        documento=documento,
        categorias=Documento.categorias
    )


@rotas_documento.route("/documentos/<int:documento_id>/excluir", methods=["GET", "POST"])
def excluir(documento_id):
    """GET: pede a confirmação. POST: exclui o documento."""
    documento = Documento.buscar_por_id(documento_id, session["usuario_id"])

    if documento is None:
        flash("Não encontramos esse documento.", "erro")
        return redirect(url_for("documento.listar"))

    if request.method == "POST":
        documento.excluir()
        flash("Documento excluído.", "sucesso")
        return redirect(url_for("documento.listar"))

    return render_template("confirmar_exclusao.html", documento=documento)
