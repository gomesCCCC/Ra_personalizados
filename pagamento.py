import os
import mercadopago
from flask import session
from frete import encontrar_endereco
from banco import retornar_pedido, buscar_cliente
from dotenv import load_dotenv
import hashlib
import hmac

load_dotenv()

sdk = mercadopago.SDK(
    os.environ["MERCADO_PAGO_ACCESS_TOKEN"]
)

def validar_assinatura(headers, argumentos):
    assinatura = headers.get("x-signature", "")
    request_id = headers.get("x-request-id")
    pagamento_id = argumentos.get("data.id")

    partes = {}
    for trecho in assinatura.split(","):
        chave, separador, valor = trecho.strip().partition("=")
        if separador:
            partes[chave] = valor

    ts = partes.get("ts")
    assinatura_recebida = partes.get("v1")

    if not all([request_id, pagamento_id, ts, assinatura_recebida]):
        return False

    mensagem = (
        f"id:{pagamento_id.lower()};"
        f"request-id:{request_id};ts:{ts};"
    )

    assinatura_esperada = hmac.new(
        os.environ["MERCADO_PAGO_WEBHOOK_SECRET"].encode(),
        mensagem.encode(),
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(
        assinatura_esperada, assinatura_recebida
    )


def consultar_pagamento(pagamento_id):
    resultado = sdk.payment().get(pagamento_id)

    print("ID consultado:", pagamento_id)
    print("Código HTTP:", resultado.get("status"))

    return resultado["response"]

def criar_pagamento(id_pedido):
    itens, nomes = retornar_pedido(id_pedido)

    if not itens:
        raise ValueError("Pedido não possui itens")


    cliente = buscar_cliente(session["ID"])
    valor_frete = encontrar_endereco(cliente["bairro"])

    preference_data = {
        "external_reference": str(id_pedido),
        #"notification_url": os.environ["MERCADO_PAGO_WEBHOOK_URL"],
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

    pagamento = resultado["response"]
    return resultado
