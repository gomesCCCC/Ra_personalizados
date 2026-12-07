from os import close
from frete import encontrar_endereco
from banco import cadastrar_cliente, inserir_pedido, reduzir_produto, buscar_cliente, alterar_status_produto_banco, \
    retornar_pedido
from werkzeug.security import generate_password_hash,check_password_hash
from banco import mostrar_produto,buscar_produto,cadastrar_produto,barra_pesquisa_produto
from flask import Flask,request,render_template,session, redirect,url_for,abort,flash
from banco import alterar_status_produto_banco,deletar_produto_banco,modificar_produto_banco,mudar_senha_banco
from banco import buscar_perfil,mostrar_pedido,mostrar_catalogo,reativar_produto,editar_cliente,mostrar_pedido_perfil,buscar_senha
import sqlite3
from pagamento import validar_assinatura, consultar_pagamento
from banco import confirmar_pagamento_banco, deletar_pedido,buscar_cliente_nome
import os
from dotenv import load_dotenv

from pathlib import Path

from pagamento import criar_pagamento

load_dotenv(Path(__file__).resolve().parent / ".env")

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

class Cliente:
    def __init__(self,ID,nome,senha,email,rua,cep,bairro,numero,telefone):
        self.ID = ID
        self.nome = nome
        self.senha = senha
        self.email = email
        self.rua = rua
        self.cep = cep
        self.bairro = bairro
        self.numero = numero

class Produto:
    def __init__(self,ID,nome,descricao,preco_centavo,imagem,ativo,estoque):
        self.ID = ID
        self.nome = nome
        self.descricao = descricao
        self.preco_centavo = preco_centavo
        self.imagem = imagem
        self.ativo = ativo
        self.estoque = estoque

@app.route("/")
def index():
    pesquisa = request.args.get("pesquisa", "").strip()
    produtos = (
        barra_pesquisa_produto(pesquisa)
        if pesquisa
        else mostrar_catalogo()
    )
    return render_template("base.html", produtos=produtos, pesquisa=pesquisa)

@app.context_processor
def fornecer_perfil_admin():
    id_cliente = session.get("ID")
    eh_admin = (
        bool(session.get("login"))
        and id_cliente is not None
        and buscar_perfil(id_cliente) == "admin"
    )


    return {"eh_admin": eh_admin}

@app.route("/cadastrar", methods=["GET"])
def pagina_cadastro():
    return render_template("cadastro.html")

@app.route("/perfil", methods=["GET"])
def pagina_perfil():
    return render_template("perfil.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")

        conexao = sqlite3.connect("personalizado.db")
        conexao.row_factory = sqlite3.Row

        try:
            resultado = conexao.execute(
                "SELECT * FROM CLIENTE WHERE EMAIL = ?",
                (email,)
            )
            conta = resultado.fetchone()
        finally:
            conexao.close()

        if conta and check_password_hash(conta["SENHA"], senha):
            session["login"] = True
            session["ID"] = conta["ID"]
            session["EMAIL"] = conta["EMAIL"]

            return redirect(url_for("index"))

        return render_template(
            "base.html",
            produtos=mostrar_produto(),
            abrir_login=True,
            erro_login="E-mail ou senha incorretos."
        ), 401

    return render_template(
        "base.html",
        produtos=mostrar_produto(),
        abrir_login=True
    )

@app.route("/logout", methods=["POST"])
def logout():
    session.pop("login",None)
    session.pop("ID",None)
    session.pop("EMAIL",None)
    return redirect(url_for("login"))

def exigir_admin():
    id_cliente = session.get("ID")

    if id_cliente is None:
        abort(401)

    if buscar_perfil(id_cliente) != "admin":
        abort(403)

@app.route("/produto/<int:ID>", methods=["GET","POST"])
def apresentar_produto(ID):
    produto = buscar_produto(ID)
    return render_template("produto.html",produto=produto)

@app.route("/del_produto/<int:ID>", methods=["POST"])
def deletar_produto(ID):
    exigir_admin()
    produto = buscar_produto(ID)

    if produto is None:
        return "Produto inexistente", 404

    resultado = deletar_produto_banco(ID)

    flash("produto deletado","sucesso")
    return redirect(
        url_for("listar_pedidos", secao="produtos"),
        code=303
    )

@app.route("/alterar_status/<int:ID>", methods=["POST"])
def alterar_status_produto(ID):
    exigir_admin()
    produto = buscar_produto(ID)
    resultado = alterar_status_produto_banco(ID)

    flash("Produto desativado.", "sucesso")
    return redirect(
        url_for("listar_pedidos", secao="produtos"),
        code=303
    )

@app.route("/reativar/<int:ID>", methods=["POST"])
def reativar(ID):
    exigir_admin()
    produto = buscar_produto(ID)
    resultado = reativar_produto(ID)
    flash("Produto reativado","sucesso")
    return redirect(
        url_for("listar_pedidos", secao="produtos"),
        code=303
    )

@app.route("/add_produto/<int:ID>", methods=["POST"])
def adicionar_produto(ID):

    produto = buscar_produto(ID)

    if produto is None:
        return "Produto não existente"

    if request.method == "POST":
        try:
            quantidade = int(request.form.get("quantidade"))
        except (TypeError, ValueError):
            return "Informe uma quantidade inteira válida.", 400

        if quantidade <= 0:
            return "Quantidade insuficiente",400

        if quantidade > produto["estoque"]:
            return "Quantidade ultrapassa o estoque",400


      
        nome = produto["nome"]
        preco = produto["preco_centavo"]
        soma_produto = preco * quantidade

        carrinho = session.get("carrinho",{})
        carrinho[str(ID)] = quantidade
        session["carrinho"] = carrinho


        return render_template("produto.html",produto=produto)

def mostrar_itens_carrinho():
    carrinho = session.get("carrinho",{})

    itens = []
    for ID,quantidade in carrinho.items():
        produto = buscar_produto(int(ID))

        if produto is not None:
            subtotal = produto["preco_centavo"] * quantidade
            conteudo_produto = {
                "ID": produto["ID"],
                "nome": produto["nome"],
                "quantidade": quantidade,
                "subtotal": subtotal,
                "valor_unitario": produto["preco_centavo"],
            }
            quantidade_produto = conteudo_produto["quantidade"]

            itens.append(conteudo_produto)






    valor_total = calcular_total(itens)
    return itens, valor_total

@app.context_processor
def fornecer_carrinho():
    itens,valor_total = mostrar_itens_carrinho()

    return {
        "itens_carrinho": itens,
        "valor_total": valor_total
    }

@app.route("/retirar/<int:ID>", methods=["POST"])
def retirar_carrinho(ID):
    carrinho = session.get("carrinho",{})

    carrinho.pop(str(ID),  None)

    session["carrinho"] = carrinho

    return redirect(url_for("index"))

def calcular_total(itens):
    valor_total = 0
    for item in itens:
        valor_total += item["subtotal"]
    return valor_total

@app.route("/cadastrar",methods=["POST"])
def cadastrar():
    perfil = {}
    if request.method == "POST":
        nome = str(request.form.get("nome")).strip()
        if nome == "":
            return "nome não pode ser nulo"

        senha = str(request.form.get("senha"))
        if len(senha) < 8:
            return "senha precisa ser maior que 8 dígitos"

        email = request.form.get("email", "").strip().lower()
        if email == "":
            return "email não pode ser nulo"

        rua = str(request.form.get("rua"))
        if rua == "":
            return "precisa ter pelo menos uma rua cadastrada"

        cep = str(request.form.get("cep"))
        if cep == "":
            return "CEP não pode ser vazio"

        bairro = str(request.form.get("bairro"))
        if bairro == "":
            return "precisa ter pelo menos um bairro cadastrado"

        telefone = str(request.form.get("telefone"))
        if telefone == "":
            return "formato de número inválido"

        numero = str(request.form.get("numero"))
        if numero == "":
            return "número não pode ser nulo"

        senha_hash = generate_password_hash(senha)

        try:
            id_cliente = cadastrar_cliente(
                nome=nome,
                senha=senha_hash,
                email=email,
                rua=rua,
                cep=cep,
                bairro=bairro,
                numero=numero,
                telefone=telefone
            )

            flash("Perfil criado", "sucesso")
            return redirect(url_for("index"),
                            code=303)
        except sqlite3.IntegrityError:
            flash("Já existe um cadastro com esses dados.", "erro")
            return redirect(url_for("pagina_cadastro"))

@app.route("/checkout", methods=["GET"])
def finalizar_compra():


    itens, valor_total = mostrar_itens_carrinho()

    if not session.get("login") or session.get("ID") is None:
        return redirect(url_for("login"))

    cliente = buscar_cliente(session["ID"])

    if cliente is None:
        abort(404)

    valor_frete = encontrar_endereco(cliente["bairro"])

    if not itens:
        return redirect(url_for("index"))
    return render_template(
        "checkout.html",
        itens=itens,
        valor_total=valor_total,
        cliente=cliente,
        valor_frete=valor_frete
    )

@app.route("/checkout", methods=["POST"])
def confirmar_pagamento():
    if not session.get("login"):
        return redirect(url_for("login"))

    id_cliente = session["ID"]
    itens, valor_total = mostrar_itens_carrinho()

    nome = buscar_cliente_nome(id_cliente)

    if not itens:
        return redirect(url_for("index"))

    try:
        pedido_id = inserir_pedido(id_cliente, itens, valor_total)
    except ValueError as error:
        return render_template(
            "checkout.html",
            itens = itens,
            valor_total = valor_total,
            error=error,
            nome=nome
        )
    try:
        resultado = criar_pagamento(pedido_id)
    except Exception:
        app.logger.exception(
            "Falha na comunicação com o Mercado Pago para o pedido %s", pedido_id
        )
        return (
            f"Pedido {pedido_id} registrado, mas não foi possível "
            "abrir o pagamento. Ele continua pendente.",
            502,
        )

    resposta = resultado.get("response", {})
    if resultado.get("status") != 201 or not resposta.get("init_point"):
        app.logger.error(
            "Mercado Pago recusou a preferência do pedido %s: status=%s; resposta=%s",
            pedido_id, resultado.get("status"), resposta,
        )
        return (
            f"Pedido {pedido_id} registrado, mas não foi possível "
            "abrir o pagamento. Ele continua pendente.",
            502,
        )

    session.pop("carrinho", None)
    return redirect(resposta["init_point"])

@app.route("/criar_produto", methods =["POST"])
def criar_produto():
    exigir_admin()
    if request.method == "POST":
        nome = str(request.form.get("nome",)).strip()

        if nome == "":
            return "Nome está vazio"

        descricao = str(request.form.get("descricao",))

        preco = float(request.form.get("preco", ))

        if preco <= 0 or not preco:
            return "formato de nome inválido"

        imagem = str(request.form.get("imagem",))

        if imagem == "":
            return  "produto precisa possuir uma foto de representação"

        estoque = int(request.form.get("estoque"))

        if estoque < 0 or not preco:
            return "estoque não deve ser valor negativo"

        id_produto = cadastrar_produto(
            nome=nome,
            descricao=descricao,
            preco=preco,
            imagem=imagem,
            status="ativo",
            estoque=estoque
        )

        flash("produto cadastrado!","sucesso")
        return redirect(
            url_for("listar_pedidos", secao="produtos"),
            code=303
        )

@app.route("/pesquisa", methods=["GET"])
def barra_pesquisa():
    return render_template("search.html")

@app.route("/pesquisa_produto",methods=["POST"])
def pesquisar_produto():
    if request.method == "POST":
        pesquisa = request.form["pesquisa"]
        resultado = barra_pesquisa_produto(pesquisa)

        return render_template("search.html",pesquisa=pesquisa,resultado=resultado)

@app.route("/editar/<int:ID>", methods=["POST"])
def modificar_produto(ID):
    exigir_admin()
    produto = buscar_produto(ID)
    if produto is None:
        return "produto inexistente",404

    if request.method == "POST":
        nome = str(request.form.get("nome", )).strip()

        if nome == "":
            return "Nome está vazio"

        descricao = str(request.form.get("descricao", ))

        preco = float(request.form.get("preco", ))

        if preco <= 0 or not preco:
            return "formato de preço inválido"

        imagem = str(request.form.get("imagem", ))

        if imagem == "":
            return "produto precisa possuir uma foto de representação"

        estoque = int(request.form.get("estoque"))

        if estoque < 0 or not estoque:
            return "estoque não deve ser valor negativo"

        modificar_produto_banco(ID, nome, descricao, preco, imagem, estoque)

        flash("Produto atualizado com sucesso.", "sucesso")
        return redirect(
            url_for("listar_pedidos", secao="produtos"),
            code=303
        )

@app.route("/editar_perfil", methods=["POST"])
def mudar_perfil():
    if not session.get("login"):
        return redirect(url_for("login"))

    id_cliente = session["ID"]
    cliente = buscar_cliente(id_cliente)

    if cliente is None:
        abort(404)

    if request.method == "POST":
       nome = request.form.get("nome").strip()

       if nome == "":
           return "nome vazio é inválido"

       rua = str(request.form.get("rua", ))

       if rua == "":
            return "rua vazia é inválido"

       cep = str(request.form.get("cep",))

       if cep == "":
           return "cep vazio é inválido"

       bairro = str(request.form.get("bairro",))

       if bairro == "":
           return "bairro vazio é inválido"

       numero = str(request.form.get("numero",))

       if numero == "":
           return "formato de número inválido"

       telefone = str(request.form.get("telefone",))

       if telefone == "" or len(telefone) < 8:
           return "formato de telefone invalido"

       editar_cliente(nome,rua,cep,bairro,numero,telefone,id_cliente)

       flash("perfil alterado","sucesso")
       return redirect(
           url_for("listar_compras", ID=session["ID"]),
           code=303
       )

@app.route("/buscar_lista_produto/<int:ID>", methods=["GET"])
def buscar_produto_perfil(ID):
    if not session.get("login"):
        return redirect(url_for("login"))

    if request.method == "GET":
        produto = buscar_produto(ID)

        return render_template("perfil.html",produto=produto)

@app.route("/buscar_compra/<int:ID>", methods=["GET"])
def listar_compras(ID):
    if not session.get("login") or session.get("ID") is None:
        return redirect(url_for("login"))

    id_cliente = session["ID"]
    cliente = buscar_cliente(id_cliente)

    if cliente is None:
        abort(404)

    pedidos = mostrar_pedido_perfil(id_cliente)

    return render_template(
        "perfil.html",
        cliente=cliente,
        pedidos=pedidos
    )

@app.route("/listar_pedido")
def listar_pedidos():
    exigir_admin()
    pedidos = mostrar_pedido()
    produtos = mostrar_produto()
    return render_template("erp.html",pedidos=pedidos, produtos=produtos)

@app.route("/mudar_senha", methods=["POST"])
def mudar_senha():
    if not session.get("login"):
        return redirect(url_for("login"))

    if request.method == "POST":
        permissao_senha = request.form.get("permissao_teste",)

        conta = buscar_senha(session["ID"])

        if conta is None:
            abort(404)

        senha_atual = conta["SENHA"]

        if check_password_hash(senha_atual,permissao_senha):
            nova_senha = request.form.get("senha","")
            confirmacao = request.form.get("confirmacao","")

            if len(nova_senha) < 8:
                return "A senha precisa ter pelo menos 8 dígitos",400

            if nova_senha != confirmacao:
                return "As senhas não batem.",400

            nova_senha = generate_password_hash(nova_senha)

            mudar_senha_banco(nova_senha,session["ID"],senha_atual)
            flash("senha alterada","sucesso")

            return  redirect(
                url_for("perfil.html",ID=session["ID"]),code=303)

        else:
            flash("senha incorreto","erro")
            return redirect(
                url_for("listar_compras", ID=session["ID"]),
                code=303
            )

@app.route("/cancelar_pedido/<int:ID>", methods=["POST"])
def cancelar_pedido(ID):
    if not session.get("login") or session.get("ID") is None:
        return redirect(url_for("login"))

    try:
        deletar_pedido(ID, session["ID"])
    except ValueError as erro:
        flash(str(erro), "erro")
    else:
        flash("Pedido cancelado", "sucesso")

    return redirect(
        url_for("listar_compras", ID=session["ID"]),
        code=303
    )






@app.route("/webhook/mercadopago", methods=["POST"])
def webhook_mercadopago():
    if not validar_assinatura(request.headers, request.args):
        return "Assinatura inválida", 401

    dados = request.get_json(silent=True) or {}
    if not isinstance(dados, dict):
        return "Notificação inválida", 400

    tipo = request.args.get("type") or dados.get("type")
    if tipo != "payment":
        return "", 200

    pagamento_id = request.args["data.id"]
    if not pagamento_id.isdecimal():
        return "ID de pagamento inválido", 400

    try:
        pagamento = consultar_pagamento(pagamento_id)

        if pagamento.get("status") != "approved":
            return "", 200

        referencia = str(pagamento.get("external_reference") or "")
        if not referencia.isdecimal():
            raise ValueError("Pagamento sem referência válida ao pedido")

        if pagamento.get("currency_id") != "BRL":
            raise ValueError("Moeda inválida")

        if pagamento.get("transaction_amount_refunded", 0):
            raise ValueError("Pagamento possui devolução")

        confirmar_pagamento_banco(
            int(referencia),
            pagamento["transaction_amount"]
        )

    except ValueError as erro:
        app.logger.warning("Pagamento não confirmado: %s", erro)
        return "Pagamento incompatível com o pedido", 400

    except Exception:
        app.logger.exception("Falha ao processar webhook")
        return "Falha temporária", 500

    return "", 200


#eu não me lembro pra que essa variável servia mas vai ficar ai mesmo
#inserir_pedido(valor_total)



if __name__ == "__main__":
    app.run(debug=False)