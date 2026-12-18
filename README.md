# Guia sobre o e-commerce 

A intenção ao desenvolver esse site foi primeiramente por conta da empresa do meu pai. Ele é dono de um negócio que envolve personalizações de produtos no geral, mas especificamente no nicho de religiões africanas. Segundo ele, havia uma certa dificuldade na demonstração dos produtos na presença de um potencial comprador, já que grande parte da mercadoria se encontrava dispersa no Instagram. 

Pensando nisso, o conceito foi criar algo simples: acessar o link e conseguir procurar e demonstrar os produtos à venda. O foco inicial não é necessariamente vender pelo site, mas sim funcionar como uma vitrine digital que mostra que o serviço não tem limites — já deixando a base pronta para um escalonamento futuro e servindo como objeto de estudo para colocar em prática o que aprofundei recentemente em Python.

<img width="883" height="260" alt="tela de exemplo" src="https://github.com/user-attachments/assets/8786fe6f-275d-4a74-9c2e-2d54ee37c309" />

# Funcionalidades

Como qualquer outro e-commerce, ele tem o fluxo onde o cliente **loga > escolhe os produtos > paga via checkout**. Nesse caso, eu não quis fazer algo complexo, e sim um fluxo objetivo, bem feito e direto ao ponto, sem funcionalidades extras desnecessárias que só ocupariam tempo.

- **Sistema de login e cadastro:** O usuário precisa fazer cadastro ou login no site e consegue visualizar os pedidos que fez. Como o site, pelo menos por enquanto, atende a região de Florianópolis e São José, criei um `dict` separando as regiões para facilitar o cálculo do frete.
- **Carrinho:** Desenvolvi um sistema onde o cliente pode pegar vários produtos e inserir em um carrinho, visualizando a quantidade e podendo retirar algum item se quiser. A lista também aparece na área de checkout.
- **Sistema de produtos:** Aqui dei uma atenção extra. Além do comportamento padrão de compra, me certifiquei de tratar casos como falta de produto, existência do item no banco de dados e situações em que o cliente tenta colocar uma quantidade maior do que há em estoque.
- **Hierarquia de cliente/admin:** Existem contas que têm acesso a um painel administrativo onde podem olhar os pedidos, além de ver, editar, desativar e criar novos produtos *(por enquanto, a permissão de admin só pode ser definida diretamente através do banco)*.
- **Checkout Pro do Mercado Pago:** Para agilizar o processo de desenvolvimento, utilizei a API do Mercado Pago para realizar o processo de pagamento.

# Ferramentas

- **Flask:** Usado na criação das rotas e requisições.
- **SQLite:** Utilizado no desenvolvimento do banco de dados por ser rápido e prático.
- **PyCharm:** Local de desenvolvimento (IDE).
- **Git:** Separação de branches e armazenamento de versões.
- **Bootstrap:** Template usado para iniciação do site.
- **CSS:** Front-end responsivo e estilo visual.
- **HTML:** Organização entre páginas.
- **JavaScript:** Leve interatividade.
- **PythonAnywhere:** Hospedagem.

**[Acesso ao site](https://gomeszzz.pythonanywhere.com/)**

> **OBS:** O site ainda está em desenvolvimento e ainda **NÃO** foi testado em um ambiente real online, somente testes próprios.
