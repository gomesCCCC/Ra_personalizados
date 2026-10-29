import sqlite3
from datetime import datetime



##----CAMPO DOS PEDIDOS----##
def inserir_pedido(id_cliente,itens,valor_total):
    conexao = sqlite3.connect("personalizado.db")
    try:
        data_pedido = datetime.now()
        data_pedido = data_pedido.strftime("%x")
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute(
            """INSERT INTO PEDIDO (ID_CLIENTE,VALOR,STATUS,DATA) values (?,?,?,?)
        """,(id_cliente,valor_total,"pendente",data_pedido))
        id_pedido = resultado.lastrowid

        for produto in itens:
            lista_item = conexao.execute("""INSERT INTO ITEM_PEDIDO (ID_PEDIDO, ID_PRODUTO, QUANTIDADE, VALOR_UNITARIO) VALUES (?,?,?,?)""",(
    id_pedido,
    produto["ID"],
    produto["quantidade"],
    produto["valor_unitario"]
))
        reduzir_produto(conexao,produto["quantidade"],produto["ID"])

        conexao.commit()

        return id_pedido
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()



##----CAMPO DOS CLIENTES----##
def cadastrar_cliente(nome,senha,email,rua,cep,bairro,numero,telefone):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute(
            """INSERT INTO CLIENTE
               (NOME, SENHA, EMAIL, RUA, CEP, BAIRRO, NUMERO, TELEFONE)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (nome, senha, email, rua, cep, bairro, numero, telefone)
        )
        conexao.commit()
        return resultado.lastrowid
    finally:
        conexao.close()

def mostrar_cliente():
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("SELECT * FROM CLIENTE")
        cliente = resultado.fetchall()
        return  cliente
    finally:
        conexao.close()

def buscar_cliente(ID):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute(
            "SELECT * FROM CLIENTE WHERE ID = ?",
            (ID,)
        )
        cliente = resultado.fetchone()
        return cliente
    finally:
        conexao.close()

##----CAMPO DOS PRODUTOS----##
def mostrar_produto():
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("SELECT * FROM PRODUTO")
        produto = resultado.fetchall()
        return produto
    finally:
        conexao.close()

def buscar_produto(ID):
   conexao = sqlite3.connect("personalizado.db")
   try:
       conexao.row_factory = sqlite3.Row
       resultado = conexao.execute("SELECT ESTOQUE FROM PRODUTO WHERE ID = ?", (ID,))
       produto = resultado.fetchone()

       return produto
   finally:
       conexao.close()

def reduzir_produto(quantia,ID):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        estoque = conexao.execute("SELECT * FROM PRODUTO WHERE ID = ?", (ID,))

        produto = estoque.fetchone()

        if produto is None:
             raise ValueError ("Produto não foi encontrado")

        if produto["estoque"] < quantia:
            raise  ValueError ("Produto não estoque o suficiente")

        resultado = conexao.execute("""
        UPDADE PRODUTO SE ESTOQUE = ESTOQUE - ? WHERE ID = ? AND ESTOQUE >= ?""",(quantia,ID,quantia))

        if resultado.rowcount !=1:
            raise ValueError("não foi possível reduzir o estoque")


    finally:
        conexao.close()




