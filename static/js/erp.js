(() => {
    'use strict';
    const menu = document.getElementById('menu-admin');
    const alternarMenu = document.getElementById('alternar-menu');
    const links = [...document.querySelectorAll('[data-secao]')];
    const paineis = [...document.querySelectorAll('[data-painel]')];
    const fecharMenu = () => {
        menu.classList.remove('menu-aberto');
        alternarMenu.setAttribute('aria-expanded', 'false');
        alternarMenu.setAttribute('aria-label', 'Abrir menu');
    };
    const mostrarSecao = (secao, atualizarURL = true) => {
        secao = secao === 'pedidos' ? 'pedidos' : 'produtos';
        paineis.forEach(painel => { painel.hidden = painel.dataset.painel !== secao; });
        links.forEach(link => {
            const ativo = link.dataset.secao === secao;
            link.classList.toggle('selecionado', ativo);
            if (ativo) link.setAttribute('aria-current', 'page');
            else link.removeAttribute('aria-current');
        });
        document.getElementById('secao-atual').textContent = secao === 'pedidos' ? 'Pedidos' : 'Produtos';
        document.title = `${secao === 'pedidos' ? 'Pedidos' : 'Produtos'} | Personaliza Axé`;
        if (atualizarURL) {
            const url = new URL(window.location.href);
            url.searchParams.set('secao', secao);
            history.pushState({secao}, '', url);
        }
        fecharMenu();
    };
    links.forEach(link => link.addEventListener('click', evento => {
        if (evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
        evento.preventDefault();
        mostrarSecao(link.dataset.secao);
    }));
    window.addEventListener('popstate', () => mostrarSecao(new URLSearchParams(location.search).get('secao'), false));
    alternarMenu.addEventListener('click', () => {
        const aberto = menu.classList.toggle('menu-aberto');
        alternarMenu.setAttribute('aria-expanded', String(aberto));
        alternarMenu.setAttribute('aria-label', aberto ? 'Fechar menu' : 'Abrir menu');
    });
    document.addEventListener('click', evento => {
        if (!menu.contains(evento.target) && !alternarMenu.contains(evento.target)) fecharMenu();
    });
    document.addEventListener('keydown', evento => {
        if (evento.key === 'Escape' && menu.classList.contains('menu-aberto')) {
            fecharMenu();
            alternarMenu.focus();
        }
    });
    mostrarSecao(new URLSearchParams(location.search).get('secao'), false);

    const normalizar = texto => String(texto).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
    const filtros = {};
    for (const secao of ['produtos', 'pedidos']) {
        const busca = document.getElementById(`busca-${secao}`);
        const filtro = document.getElementById(`filtro-${secao}`);
        const linhas = [...document.querySelectorAll(secao === 'produtos' ? '[data-produto-linha]' : '[data-pedido-linha]')];
        const vazio = document.getElementById(`${secao}-sem-resultado`);
        const tabela = document.getElementById(`tabela-${secao}`);
        const contagem = document.getElementById(`contagem-${secao}`);
        if (!tabela || !vazio || !contagem) continue;
        filtros[secao] = () => {
            const termo = normalizar(busca.value);
            const escolha = filtro.value;
            let total = 0;
            linhas.forEach(linha => {
                const texto = secao === 'produtos' ? linha.dataset.busca : `${linha.dataset.id} ${linha.dataset.cliente}`;
                const correspondeFiltro = escolha === 'todos' ||
                    (escolha === 'sem-estoque' && Number(linha.dataset.estoque) <= 0) ||
                    escolha === linha.dataset.status;
                const visivel = normalizar(texto).includes(termo) && correspondeFiltro;
                linha.hidden = !visivel;
                if (visivel) total++;
            });
            vazio.hidden = total !== 0;
            tabela.closest('.tabela-rolagem').hidden = total === 0;
            const singular = secao === 'produtos' ? 'produto' : 'pedido';
            contagem.textContent = `${total} ${singular}${total === 1 ? '' : 's'} de ${linhas.length}`;
        };
        busca.addEventListener('input', filtros[secao]);
        filtro.addEventListener('change', filtros[secao]);
    }
    document.querySelectorAll('[data-limpar]').forEach(botao => botao.addEventListener('click', () => {
        const secao = botao.dataset.limpar;
        const busca = document.getElementById(`busca-${secao}`);
        busca.value = '';
        document.getElementById(`filtro-${secao}`).value = 'todos';
        filtros[secao]?.();
        busca.focus();
    }));

    const modalProduto = document.getElementById('modal-produto');
    const formProduto = document.getElementById('form-produto');
    const imagem = document.getElementById('produto-imagem');
    const previa = document.getElementById('previa-produto');
    const placeholder = document.getElementById('previa-placeholder');
    const mensagemPrevia = document.getElementById('previa-mensagem');
    let atrasoPrevia;
    const atualizarPrevia = () => {
        const caminho = imagem.value.trim();
        previa.hidden = true;
        placeholder.hidden = false;
        if (!caminho) {
            previa.removeAttribute('src');
            mensagemPrevia.textContent = 'A imagem aparece aqui quando o caminho for informado.';
            return;
        }
        let endereco;
        if (/^https?:\/\//i.test(caminho) || caminho.startsWith('/static/')) endereco = caminho;
        else endereco = modalProduto.dataset.static + (caminho.startsWith('static/') ? caminho.slice(7) : caminho);
        mensagemPrevia.textContent = 'Carregando imagem...';
        previa.src = endereco;
    };
    previa.addEventListener('load', () => {
        previa.hidden = false;
        placeholder.hidden = true;
        mensagemPrevia.textContent = 'Confira se esta é a imagem desejada.';
    });
    previa.addEventListener('error', () => {
        previa.hidden = true;
        placeholder.hidden = false;
        mensagemPrevia.textContent = 'Não foi possível carregar a imagem. Confira o caminho informado.';
    });
    imagem.addEventListener('input', () => {
        clearTimeout(atrasoPrevia);
        atrasoPrevia = setTimeout(atualizarPrevia, 350);
    });
    const abrirProduto = (produto, url) => {
        formProduto.reset();
        formProduto.action = url || modalProduto.dataset.urlCriar;
        const editar = Boolean(produto);
        document.getElementById('titulo-modal-produto').textContent = editar ? 'Editar produto' : 'Adicionar produto';
        document.getElementById('salvar-produto').textContent = editar ? 'Salvar alterações' : 'Adicionar produto';
        if (produto) {
            for (const campo of ['nome', 'descricao', 'preco', 'imagem', 'estoque']) formProduto.elements[campo].value = produto[campo] ?? '';
        }
        atualizarPrevia();
        modalProduto.showModal();
        document.getElementById('produto-nome').focus();
    };
    document.querySelectorAll('[data-novo-produto]').forEach(botao => botao.addEventListener('click', () => abrirProduto()));
    document.querySelectorAll('[data-editar]').forEach(botao => botao.addEventListener('click', () => {
        abrirProduto(JSON.parse(botao.dataset.produto), botao.dataset.url);
    }));

    const modalConfirmacao = document.getElementById('modal-confirmacao');
    const formConfirmacao = document.getElementById('form-confirmacao');
    document.querySelectorAll('[data-confirmar]').forEach(botao => {
    botao.addEventListener('click', () => {
        const excluir = botao.dataset.confirmar === 'excluir';
        const reativar = botao.dataset.confirmar === 'reativar';
        const acao = excluir ? 'Excluir' : reativar ? 'Reativar' : 'Desativar';

        document.getElementById('titulo-confirmacao').textContent =
            `${acao} produto?`;

        document.getElementById('texto-confirmacao').textContent = excluir
            ? `“${botao.dataset.nome}” será removido do cadastro.`
            : `“${botao.dataset.nome}” será marcado como ${
                reativar ? 'ativo' : 'inativo'
            }. Os dados e o estoque serão mantidos.`;

        const confirmar = document.getElementById('confirmar-acao');
        confirmar.textContent = `${acao} produto`;
        confirmar.className =
            'botao ' + (excluir ? 'botao-perigo' : 'botao-principal');

        formConfirmacao.action = botao.dataset.url;
        modalConfirmacao.showModal();
    });
});
    document.querySelectorAll('[data-fechar]').forEach(botao => botao.addEventListener('click', () => botao.closest('dialog').close()));
    document.querySelectorAll('dialog').forEach(dialogo => dialogo.addEventListener('click', evento => {
        if (evento.target !== dialogo) return;
        const r = dialogo.getBoundingClientRect();
        if (evento.clientX < r.left || evento.clientX > r.right || evento.clientY < r.top || evento.clientY > r.bottom) dialogo.close();
    }));
    document.querySelectorAll('[data-imagem-produto]').forEach(img => {
        const fallback = () => { img.hidden = true; img.nextElementSibling.hidden = false; };
        img.addEventListener('error', fallback);
        if (img.complete && img.naturalWidth === 0) fallback();
    });
    document.querySelectorAll('[data-logo]').forEach(img => {
        const fallback = () => { img.hidden = true; img.nextElementSibling.hidden = false; };
        img.addEventListener('error', fallback);
        if (img.complete && img.naturalWidth === 0) fallback();
    });
    for (const form of [formProduto, formConfirmacao]) {
        form.addEventListener('submit', evento => {
            if (form.dataset.enviando === 'true') { evento.preventDefault(); return; }
            if (form === formProduto) {
                for (const nome of ['nome', 'imagem']) {
                    const campo = form.elements[nome];
                    if (!campo.value.trim()) {
                        evento.preventDefault();
                        campo.setCustomValidity('Preencha este campo.');
                        campo.reportValidity();
                        campo.addEventListener('input', () => campo.setCustomValidity(''), {once:true});
                        return;
                    }
                }
            }
            form.dataset.enviando = 'true';
            const botao = form.querySelector('[type="submit"]');
            botao.disabled = true;
            botao.textContent = 'Salvando...';
        });
    }
    window.addEventListener('pageshow', evento => { if (evento.persisted) window.location.reload(); });
})();
