from banco import mostrar_produto,buscar_produto
from flask import Flask,request,render_template
import sqlite3

app = Flask(__name__)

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





if __name__ == "__main__":
    app.run(debug=True)