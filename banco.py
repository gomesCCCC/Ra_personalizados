import sqlite3

def mostrar_produto():
    conexao = sqlite3.connect("personalizado.db")
    conexao.row_factory = sqlite3.Row
    resultado = conexao.execute("SELECT * FROM PRODUTO")
    produto = resultado.fetchall()
    return produto

def buscar_produto(ID):
    conexao = sqlite3.connect("personalizado.db")
    conexao.row_factory = sqlite3.Row
    resultado = conexao.execute("SELECT * FROM PRODUTO WHERE ID = ?",(ID,))
    produto = resultado.fetchone()
    return produto
