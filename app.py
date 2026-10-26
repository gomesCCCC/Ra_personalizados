from banco import mostrar_produto,buscar_produto
from flask import Flask,request,render_template,session, redirect,url_for
import sqlite3

app = Flask(__name__)
app.secret_key ="chave_123"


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
    produto = mostrar_produto()
    produtos = produto
    return  render_template("base.html",produtos=produtos)

@app.route("/produto/<int:ID>", methods=["GET","POST"])
def apresentar_produto(ID):
    produto = buscar_produto(ID)
    return render_template("produto.html",produto=produto)

@app.route("/add_produto/<int:ID>", methods=["POST"])
def adicionar_produto(ID):
    produto = buscar_produto(ID)
    if request.method == "POST":
        try:
            quantidade = int(request.form.get("quantidade"))
        except (TypeError, ValueError):
            return "Informe uma quantidade inteira válida.", 400

        if quantidade <= 0:
            return "Quantidade insuficiente",400

        if quantidade > produto["estoque"]:
            return "Quantidade ultrapassa o estoque",400

        if produto is None:
            raise "Produto não existente"

        if produto["status"] == 0 or produto["status"] == "desativado":
            return "produto indisponível",400
      
        nome = produto["nome"]
        preco = produto["preco_centavo"]
        soma_produto = preco * quantidade

        carrinho = session.get("carrinho",{})
        carrinho[str(ID)] = quantidade
        session["carrinho"] = carrinho

        print("Carrinho:", session["carrinho"])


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
                "subtotal": subtotal
            }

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


@app.route("/checkout" ,methods=["GET"])
def finalizar_compra():
    itens,valor_total = mostrar_itens_carrinho()

    if not itens:
        return redirect(url_for("index"))
    return render_template("checkout.html",itens=itens,valor_total=valor_total)


if __name__ == "__main__":
    app.run(debug=True)