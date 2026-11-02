import os
import mercadopago
from banco import retornar_pedido
from dotenv import load_dotenv

load_dotenv()

sdk = mercadopago.SDK(
    os.environ["MERCADO_PAGO_ACCESS_TOKEN"]
)

def criar_pagamento(id_pedido):
    itens, nomes = retornar_pedido(id_pedido)

    if not itens:
        raise ValueError("Pedido não possui itens")

    preference_data = {"items": []}

    for item, nome in zip(itens, nomes):
        preference_data["items"].append({
            "title": nome,
            "quantity": int(item["QUANTIDADE"]),
            "unit_price": item["VALOR_UNITARIO"],
            "currency_id": "BRL"
        })

    resultado = sdk.preference().create(preference_data)
    return resultado
