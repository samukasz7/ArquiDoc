from flask import Blueprint, render_template, request, redirect, url_for, session, flash

from classes.usuario import Usuario

# Blueprint é um grupo de rotas guardado em um arquivo separado.
# O app.py "liga" este grupo ao aplicativo principal.
rotas_usuario = Blueprint("usuario", __name__)


@rotas_usuario.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    """GET: mostra o formulário. POST: cria a conta."""
    nome = ""
    email = ""

    # POST = o formulário foi enviado
    if request.method == "POST":
        nome = request.form["nome"].strip()
        email = request.form["email"].strip().lower()
        senha = request.form["senha"]
        confirmacao = request.form["confirmacao"]

        if nome == "" or email == "" or senha == "":
            flash("Preencha todos os campos.", "erro")
        elif len(senha) < 6:
            flash("A senha precisa ter pelo menos 6 caracteres.", "erro")
        elif senha != confirmacao:
            flash("As senhas não são iguais. Digite a mesma senha nos dois campos.", "erro")
        elif Usuario.buscar_por_email(email) is not None:
            flash("Já existe uma conta com este e-mail. Entre nela ou use outro e-mail.", "erro")
        else:
            usuario = Usuario(nome, email)
            usuario.definir_senha(senha)
            usuario.salvar()

            flash("Conta criada. Agora é só entrar.", "sucesso")
            return redirect(url_for("usuario.login"))

    # GET (primeira visita) ou POST com erro: mostra o formulário
    return render_template("cadastro.html", nome=nome, email=email)


@rotas_usuario.route("/login", methods=["GET", "POST"])
def login():
    """GET: mostra o formulário. POST: confere e-mail e senha."""
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        senha = request.form["senha"]

        usuario = Usuario.buscar_por_email(email)

        if usuario is not None and usuario.conferir_senha(senha):
            # A session guarda dados do usuário entre uma página e outra.
            # É isso que mantém a pessoa "logada".
            session["usuario_id"] = usuario.id
            session["primeiro_nome"] = usuario.nome.split()[0]
            return redirect(url_for("documento.inicio"))

        flash("E-mail ou senha incorretos. Confira os dados e tente de novo.", "erro")

    return render_template("login.html")


@rotas_usuario.route("/sair")
def sair():
    """Encerra o login do usuário."""
    session.clear()
    flash("Você saiu do ArquiDoc.", "sucesso")
    return redirect(url_for("usuario.login"))
