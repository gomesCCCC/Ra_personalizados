from banco import mostrar_produto,buscar_produto
from flask import Flask,request,render_template,session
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
        quantidade = int(request.form.get("quantidade"))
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
                "ID":produto["ID"],
                "nome":produto["nome"],
                "quantidade": quantidade,
                "subtotal": subtotal
            }

            itens.append(conteudo_produto)
    return itens


@app.context_processor
def fornecer_carrinho():
    return {"itens_carrinho": mostrar_itens_carrinho()}

@app.route("/retirar", methods=["DELETE"])
def retirar_carrinho(ID):
    produto = buscar_produto(int(ID))
    carrinho = session.get("carrinho",{})
    if request.method == "DELETE":
        carrinho["ID"](ID)






if __name__ == "__main__":
    app.run(debug=True)