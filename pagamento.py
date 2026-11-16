import os
import mercadopago
from flask import session
from frete import encontrar_endereco
from banco import retornar_pedido, buscar_cliente
from dotenv import load_dotenv
load_dotenv()

sdk = mercadopago.SDK(
    os.environ["MERCADO_PAGO_ACCESS_TOKEN"]
)

def criar_pagamento(id_pedido):
    itens, nomes = retornar_pedido(id_pedido)

    if not itens:
        raise ValueError("Pedido não possui itens")


    cliente = buscar_cliente(session["ID"])
    valor_frete = encontrar_endereco(cliente["bairro"])

    preference_data = {
        "items": [],
        "shipments": {
            "cost": float(valor_frete),
            "mode": "not_specified"
        }
    }

    for item, nome in zip(itens, nomes):
        preference_data["items"].append({
            "title": nome,
            "quantity": int(item["QUANTIDADE"]),
            "unit_price": item["VALOR_UNITARIO"],
            "currency_id": "BRL"
        })

    resultado = sdk.preference().create(preference_data)
    return resultado
