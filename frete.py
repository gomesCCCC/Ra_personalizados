def encontrar_endereco(bairro):
    BAIRROS_POR_REGIAO = {
        "São José": {
            "Barreiros e entorno": [
                "Areias",
                "Barreiros",
                "Bela Vista",
                "Ipiranga",
                "Jardim Cidade de Florianópolis",
                "Jardim Santiago",
                "Nossa Senhora do Rosário",
                "Pedregal",
                "Real Parque",
                "Serraria",
            ],
            "Campinas e Kobrasol": [
                "Campinas",
                "Kobrasol",
            ],
            "Demais bairros de São José": [
                "Alto Forquilhas",
                "Bosque das Mansões",
                "Centro",
                "Colônia Santana",
                "Distrito Industrial",
                "Fazenda Santo Antônio",
                "Flor de Nápolis",
                "Forquilhas Leste",
                "Forquilhas Oeste",
                "Forquilhinha",
                "Pagará",
                "Picadas do Sul",
                "Ponta de Baixo",
                "Potecas",
                "Praia Comprida",
                "Roçado",
                "São Luiz",
                "Sertão do Maruim",
            ],
        },
        "Florianópolis": {
            "Central": [
                "Agronômica",
                "Centro",
                "José Mendes",
                "Carvoeira",
                "Córrego Grande",
                "Itacorubi",
                "Pantanal",
                "Santa Mônica",
                "Trindade",
                "João Paulo",
                "Monte Verde",
                "Saco Grande",
                "Costeira do Pirajubaé",
                "Saco dos Limões",
            ],
            "Continental": [
                "Balneário",
                "Canto",
                "Capoeiras",
                "Coloninha",
                "Estreito",
                "Jardim Atlântico",
                "Monte Cristo",
                "Abraão",
                "Bom Abrigo",
                "Coqueiros",
                "Itaguaçu",
                "Jardim Capoeiras",
            ],
            "Norte da Ilha": [
                "Cachoeira do Bom Jesus",
                "Ponta das Canas",
                "Praia Brava",
                "Vargem do Bom Jesus",
                "Vargem Grande",
                "Canasvieiras",
                "Daniela",
                "Jurerê",
                "Praia do Forte",
                "Ingleses",
                "Santinho",
                "Ratones",
                "Vargem Pequena",
                "Cacupé",
                "Sambaqui",
                "Santo Antônio de Lisboa",
            ],
            "Sul da Ilha": [
                "Alto Ribeirão",
                "Ribeirão da Ilha",
                "Armação",
                "Pântano do Sul",
                "Campeche",
                "Morro das Pedras",
                "Rio Tavares",
                "Carianos",
                "Tapera da Base",
            ],
            "Leste da Ilha": [
                "Costa da Lagoa",
                "Lagoa da Conceição",
                "Moçambique",
                "Rio Vermelho",
                "Barra da Lagoa",
            ],
        },
    }

    REGIOES_POR_BAIRRO = {
        (cidade, bairro): (cidade, regiao)
        for cidade, regioes in BAIRROS_POR_REGIAO.items()
        for regiao, bairros in regioes.items()
        for bairro in bairros
    }

    TAXAS = {
        ("São José", "Barreiros e entorno"): 5,
        ("São José", "Campinas e Kobrasol"): 5,
        ("São José", "Demais bairros de São José"): 10,
        ("Florianópolis", "Central"): 5,
        ("Florianópolis", "Continental"): 15,
        ("Florianópolis", "Norte da Ilha"): 10,
        ("Florianópolis", "Sul da Ilha"): 10,
        ("Florianópolis", "Leste da Ilha"): 15,
    }

    for (cidade, nome_bairro), regiao in REGIOES_POR_BAIRRO.items():
        if bairro == f"{cidade}|{nome_bairro}":
            taxa_regiao = TAXAS[regiao]

            if taxa_regiao is None:
                raise ValueError("Entrega indisponível para essa região")

            return taxa_regiao

    raise ValueError("Bairro de entrega inválido")


