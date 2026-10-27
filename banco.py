import sqlite3

##----CAMPO DOS CLIENTES----##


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
       resultado = conexao.execute("SELECT * FROM PRODUTO WHERE ID = ?", (ID,))
       produto = resultado.fetchone()
       return produto
   finally:
       conexao.close()
