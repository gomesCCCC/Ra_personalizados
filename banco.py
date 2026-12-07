import sqlite3
from datetime import datetime
from frete import encontrar_endereco
from decimal import Decimal



##----CAMPO DOS PEDIDOS----##

def mostrar_pedido():
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("SELECT * FROM PEDIDO ORDER BY ID DESC")
        return resultado.fetchall()
    finally:
        conexao.close()

def mostrar_pedido_perfil(ID):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute(
            """
            SELECT *,
                CASE
                    WHEN STATUS = 'pendente'
                         AND EXPIRA_EM <= datetime('now')
                    THEN 1
                    ELSE 0
                END AS PRAZO_ENCERRADO
            FROM PEDIDO
            WHERE ID_CLIENTE = ?
            ORDER BY ID DESC
            """,
            (ID,)
        )
        return resultado.fetchall()
    finally:
        conexao.close()

def retornar_pedido(id_pedido):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute(
            "SELECT * FROM ITEM_PEDIDO WHERE ID_PEDIDO = ?",(id_pedido,)
        )
        itens = resultado.fetchall()

        nomes = []
        for item in itens:
            resultado_nome = conexao.execute(
                "SELECT NOME FROM PRODUTO WHERE ID = ?",(item["ID_PRODUTO"],)
            )

            produto = resultado_nome.fetchone()
            if produto is None:
                raise ValueError("Produto do pedido não encontrado")

            nomes.append(produto["NOME"])
        return itens, nomes
    finally:
        conexao.close()

def inserir_pedido(id_cliente,itens,valor_total):
    conexao = sqlite3.connect("personalizado.db")
    try:
        data_pedido = datetime.now()
        data_pedido = data_pedido.strftime("%x")
        conexao.row_factory = sqlite3.Row
        cliente = conexao.execute(
            "SELECT BAIRRO FROM CLIENTE WHERE ID = ?",
            (id_cliente,)
        ).fetchone()

        if cliente is None:
            raise ValueError("Cliente não encontrado")

        valor_frete = encontrar_endereco(cliente["BAIRRO"])
        valor_total += valor_frete

        resultado = conexao.execute(
            """
            INSERT INTO PEDIDO (
                ID_CLIENTE, VALOR, STATUS, DATA, EXPIRA_EM
            )
            VALUES (?, ?, ?, ?, datetime('now', '+24 hours'))
            """,
            (id_cliente, valor_total, "pendente", data_pedido)
        )
        id_pedido = resultado.lastrowid

        for produto in itens:
            reduzir_produto(conexao, produto["quantidade"], produto["ID"])
            lista_item = conexao.execute("""INSERT INTO ITEM_PEDIDO (ID_PEDIDO, ID_PRODUTO, QUANTIDADE, VALOR_UNITARIO) VALUES (?,?,?,?)""",(
    id_pedido,
    produto["ID"],
    produto["quantidade"],
    produto["valor_unitario"]
))


        conexao.commit()
        retornar_pedido(id_pedido)
        return id_pedido
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def deletar_pedido(id_pedido,id_cliente):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        pedido = conexao.execute(
            "SELECT * FROM PEDIDO WHERE ID = ? AND ID_CLIENTE = ?",
            (id_pedido, id_cliente)
        ).fetchone()

        if pedido is None:
            raise ValueError("Pedido não encontrado para este cliente")

        if pedido["STATUS"] != "pendente":
            raise ValueError("Este pedido não permite cancelamento")

        resultado = conexao.execute(
            """
            UPDATE PEDIDO SET STATUS = ?
            WHERE ID = ? AND ID_CLIENTE = ? AND STATUS = ?
            """,
            ("cancelado", id_pedido, id_cliente, "pendente")
        )

        if resultado.rowcount != 1:
            raise ValueError("Não foi possível cancelar o pedido")
        itens = conexao.execute(
            """
            SELECT ID_PRODUTO, QUANTIDADE
            FROM ITEM_PEDIDO
            WHERE ID_PEDIDO = ?
            """,
            (id_pedido,)
        ).fetchall()

        for item in itens:
            produto = conexao.execute(
                "UPDATE PRODUTO SET ESTOQUE = ESTOQUE + ? WHERE ID = ?",
                (item["QUANTIDADE"], item["ID_PRODUTO"])
            )

            if produto.rowcount != 1:
                raise ValueError("Produto não encontrado para devolver o estoque")

        conexao.commit()
        return "Pedido cancelado"
    except Exception:
        conexao.rollback()
        raise
    finally:
        conexao.close()

def mudar_status_pedido(id_pedido):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        if id_pedido is None:
            raise ValueError("pedido não existe")

        novo_status = "finalizado"
        consulta = conexao.execute("UPDATE PEDIDO SET STATUS = ? WHERE ID = ?",(novo_status,id_pedido))
        conexao.commit()
        return "Pedido finalizado"
    finally:
        conexao.close()

def calcular_frete(id_cliente,id_pedido):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row

        cliente = conexao.execute(
            "SELECT BAIRRO FROM CLIENTE WHERE ID = ?",
            (id_cliente,)
        ).fetchone()

        if cliente is None:
            raise ValueError("Cliente não encontrado")

        taxa_regiao = encontrar_endereco(cliente["BAIRRO"])
        resultado = conexao.execute("UPDATE PEDIDO SET VALOR = VALOR + ? WHERE ID = ?",(taxa_regiao,id_pedido))
        conexao.commit()
        return taxa_regiao
    finally:
        conexao.close()

def confirmar_pagamento_banco(id_pedido, valor_pago):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        conexao.execute("BEGIN IMMEDIATE")

        pedido = conexao.execute(
            "SELECT VALOR, STATUS FROM PEDIDO WHERE ID = ?",
            (id_pedido,)
        ).fetchone()

        if pedido is None:
            raise ValueError("Pedido não encontrado")

        esperado = Decimal(str(pedido["VALOR"]))
        recebido = Decimal(str(valor_pago))

        if not recebido.is_finite() or recebido != esperado:
            raise ValueError("Valor do pagamento diferente do pedido")

        conexao.execute(
            """
            UPDATE PEDIDO SET STATUS = 'pago'
            WHERE ID = ? AND STATUS = 'pendente'
            """,
            (id_pedido,)
        )

        conexao.commit()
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

def buscar_cliente_nome(ID):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute(
            "SELECT NOME FROM CLIENTE WHERE ID = ?",(ID,)
        )

        nome = resultado.fetchone()
        return nome
    finally:
        conexao.close()

def editar_cliente(nome, rua, cep, bairro, numero, telefone, id_cliente):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        conexao.execute("""UPDATE CLIENTE SET NOME = ?, RUA = ?, CEP = ?, BAIRRO = ?, NUMERO = ?, TELEFONE = ? WHERE ID = ?""",(nome,rua,cep,bairro,numero,telefone,id_cliente))
        conexao.commit()
    finally:
        conexao.close()

def buscar_perfil(id_cliente):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("SELECT PERFIL FROM CLIENTE WHERE ID = ?",(id_cliente,))
        cliente = resultado.fetchone()
        return cliente[0] if cliente else None
    finally:
        conexao.close()

def buscar_senha(id_cliente):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("SELECT SENHA FROM CLIENTE WHERE ID = ?",(id_cliente,))
        senha = resultado.fetchone()
        return senha
    finally:
        conexao.close()

def mudar_senha_banco(nova_senha,id_cliente,senha):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("UPDATE CLIENTE SET SENHA = ? WHERE ID = ? AND SENHA = ?",(nova_senha,id_cliente,senha))
        conexao.commit()
    finally:
        conexao.close()

##----CAMPO DOS PRODUTOS----##

def cadastrar_produto(nome,descricao,preco,imagem,status,estoque):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("""INSERT INTO PRODUTO (NOME,DESCRICAO,PRECO_CENTAVO,IMAGEM,ATIVO,ESTOQUE)
        VALUES (?,?,?,?,?,?)""",(nome,descricao,preco,imagem,status,estoque))
        conexao.commit()
        return resultado.lastrowid
    finally:
        conexao.close()


def mostrar_catalogo():
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("SELECT * FROM PRODUTO WHERE ATIVO = ?",("ativo",))
        produto = resultado.fetchall()
        return produto
    finally:
        conexao.close()

def mostrar_produto():
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("SELECT * FROM PRODUTO")
        produto = resultado.fetchall()
        return produto
    finally:
        conexao.close()

def barra_pesquisa_produto(pesquisa):
    conexao = sqlite3.connect("personalizado.db")
    try:
        termo = f"%{pesquisa.strip()}%"
        conexao.row_factory = sqlite3.Row
        termo = f"%{pesquisa.strip()}%"

        resultado = conexao.execute(
            """SELECT * FROM PRODUTO
               WHERE ATIVO = ?
               AND (NOME LIKE ? OR DESCRICAO LIKE ?)""",
            ("ativo", termo, termo)
        )
        produtos = resultado.fetchall()
        return produtos
    finally:
        conexao.close()


def buscar_produto(ID):
   conexao = sqlite3.connect("personalizado.db")
   try:
       conexao.row_factory = sqlite3.Row
       resultado = conexao.execute("SELECT * FROM PRODUTO WHERE ID = ? AND ATIVO = ?", (ID,"ativo"))
       produto = resultado.fetchone()

       return produto
   finally:
       conexao.close()


def deletar_produto_banco(ID):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("DELETE FROM PRODUTO WHERE ID = ?",(ID,))
        conexao.commit()
        return "produto deletado."
    finally:
        conexao.close()

def reduzir_produto(conexao,quantia,ID):
    try:
        estoque = conexao.execute("SELECT * FROM PRODUTO WHERE ID = ?", (ID,))

        produto = estoque.fetchone()

        if produto is None:
             raise ValueError ("Produto não foi encontrado")

        if produto["estoque"] < quantia:
            raise  ValueError ("Produto não tem estoque o suficiente")

        resultado = conexao.execute("""
        UPDATE PRODUTO SET ESTOQUE = ESTOQUE - ? WHERE ID = ? AND ESTOQUE >= ?""",(quantia,ID,quantia))

        if resultado.rowcount !=1:
            raise ValueError("não foi possível reduzir o estoque")
    except ValueError as error:
        print("erro:",error)
        raise

def alterar_status_produto_banco(ID):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("UPDATE PRODUTO SET ATIVO = ? WHERE ID = ?",("Inativo",ID))
        conexao.commit()
        return "status alterado"
    finally:
        conexao.close()

def modificar_produto_banco(ID, nome, descricao, preco_centavo, imagem, quantidade):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute(
            """UPDATE PRODUTO
               SET NOME = ?, DESCRICAO = ?, PRECO_CENTAVO = ?,
                   IMAGEM = ?, ESTOQUE = ?
               WHERE ID = ?""",
            (nome, descricao, preco_centavo, imagem, quantidade, ID)
        )
        conexao.commit()
        return "produto editado"
    finally:
        conexao.close()

def reativar_produto(ID):
    conexao = sqlite3.connect("personalizado.db")
    try:
        conexao.row_factory = sqlite3.Row
        resultado = conexao.execute("UPDATE PRODUTO SET ATIVO = ? WHERE ID = ?",("ativo",ID))
        resultado.fetchall()
        conexao.commit()
    finally:
        conexao.close()