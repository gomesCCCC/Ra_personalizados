from banco import mostrar_produto
from flask import Flask,request,render_template
import sqlite3

app = Flask(__name__)

con = sqlite3.connect("personalizado.db")
cur = con.cursor()

res = cur.execute("SELECT * FROM PRODUTO")
print(res.fetchone())
con.commit()





class Produto:
    def __init__(self,ID,nome,descricao,preco_centavo,imagem,ativo):
        self.ID = ID
        self.nome = nome
        self.descricao = descricao
        self.preco_centavo = preco_centavo
        self.imagem = imagem
        self.ativo = ativo


@app.route("/")
def index():
    produto = mostrar_produto()
    produtos = produto
    return  render_template("index.html",produtos=produtos)






if __name__ == "__main__":
    app.run(debug=True)