/* Personaliza Axé — perfil. Os formulários usam POST nas rotas do Flask. */
(() => {
    'use strict';

    const secoes = [...document.querySelectorAll('[data-secao-perfil]')];
    const links = [...document.querySelectorAll('[data-abrir-secao]')];
    const porId = new Map(secoes.map(secao => [secao.id, secao]));
    const formularioSenha = document.getElementById('form-senha');
    const formularioDados = document.getElementById('form-dados');

    // Sem JS, as três seções e os formulários continuam disponíveis na página.
    function mostrarSecao(id, focar = false) {
        const atual = porId.has(id) ? id : 'pedidos';
        secoes.forEach(secao => { secao.hidden = secao.id !== atual; });
        links.forEach(link => {
            const selecionado = link.dataset.abrirSecao === atual;
            link.classList.toggle('selecionado', selecionado);
            if (selecionado) link.setAttribute('aria-current', 'location');
            else link.removeAttribute('aria-current');
        });
        if (focar) porId.get(atual)?.querySelector('h2')?.focus();
    }

    if (secoes.length) {
        document.body.classList.add('perfil-com-js');
        mostrarSecao(location.hash.slice(1));
        window.addEventListener('hashchange', () => {
            const destino = location.hash.slice(1);
            // O link de pular conteúdo leva ao main sem trocar a seção aberta.
            if (porId.has(destino) || !destino) mostrarSecao(destino, true);
        });
        // Também dá foco se o cliente selecionar novamente a seção atual.
        links.forEach(link => link.addEventListener('click', () => {
            if (location.hash === link.hash) mostrarSecao(link.dataset.abrirSecao, true);
        }));
    }

    document.querySelectorAll('[data-fechar-aviso]').forEach(botao => {
        botao.addEventListener('click', () => botao.closest('.aviso')?.remove());
    });

    document.querySelectorAll('[data-mostrar-senha]').forEach(botao => {
        const campo = document.getElementById(botao.dataset.mostrarSenha);
        if (!campo) return;
        const rotulo = botao.getAttribute('aria-label');
        botao.hidden = false;
        botao.addEventListener('click', () => {
            const mostrar = campo.type === 'password';
            campo.type = mostrar ? 'text' : 'password';
            botao.textContent = mostrar ? 'Ocultar' : 'Mostrar';
            botao.setAttribute('aria-pressed', String(mostrar));
            botao.setAttribute('aria-label', mostrar ? rotulo.replace('Mostrar', 'Ocultar') : rotulo);
        });
    });

    if (formularioSenha) {
        const nova = document.getElementById('senha-nova');
        const confirmacao = document.getElementById('senha-confirmacao');
        const ajuda = document.getElementById('ajuda-confirmacao');
        const avisoCaps = document.getElementById('aviso-caps');
        function conferirConfirmacao() {
            const diferente = confirmacao.value.length > 0 && confirmacao.value !== nova.value;
            confirmacao.setCustomValidity(diferente ? 'As senhas não coincidem. Digite a nova senha novamente.' : '');
            confirmacao.setAttribute('aria-invalid', String(diferente));
            ajuda.textContent = diferente ? 'As senhas ainda não coincidem.' : 'Digite a nova senha novamente.';
            ajuda.classList.toggle('invalido', diferente);
        }
        [nova, confirmacao].forEach(campo => campo.addEventListener('input', conferirConfirmacao));
        formularioSenha.querySelectorAll('input[type="password"]').forEach(campo => {
            ['keydown', 'keyup'].forEach(evento => campo.addEventListener(evento, e => {
                if (typeof e.getModifierState === 'function') avisoCaps.hidden = !e.getModifierState('CapsLock');
            }));
            campo.addEventListener('blur', () => { avisoCaps.hidden = true; });
        });
        formularioSenha.addEventListener('submit', evento => {
            conferirConfirmacao();
            if (!formularioSenha.checkValidity()) {
                evento.preventDefault();
                formularioSenha.reportValidity();
            }
        });
    }

    if (formularioDados) {
        const campos = [...formularioDados.querySelectorAll('input[name]:not([type="hidden"])')];
        const salvar = formularioDados.querySelector('button[type="submit"]');
        const estado = document.getElementById('estado-dados');
        const originais = new Map(campos.map(campo => [campo.name, campo.value]));
        const temAlteracoes = () => campos.some(campo => campo.value !== originais.get(campo.name));
        function atualizarEstado() {
            const alterado = temAlteracoes();
            salvar.disabled = !alterado;
            estado.textContent = alterado ? 'Você tem alterações para salvar.' : 'Nenhuma alteração pendente.';
        }
        campos.forEach(campo => {
            campo.addEventListener('input', () => {
                campo.setCustomValidity('');
                atualizarEstado();
            });
            campo.addEventListener('change', atualizarEstado);
        });
        formularioDados.addEventListener('reset', () => {
            campos.forEach(campo => campo.setCustomValidity(''));
            // O evento reset acontece antes de o navegador restaurar os valores.
            setTimeout(atualizarEstado, 0);
        });
        formularioDados.addEventListener('submit', evento => {
            campos.forEach(campo => {
                if (!campo.value.trim()) campo.setCustomValidity('Preencha este campo.');
            });
            if (!formularioDados.checkValidity()) {
                evento.preventDefault();
                formularioDados.reportValidity();
            }
        });
        atualizarEstado();
        window.addEventListener('pageshow', atualizarEstado);
    }

    // Filtros locais atuam somente sobre os pedidos já enviados pelo backend.
    const busca = document.getElementById('busca-pedidos');
    const filtro = document.getElementById('filtro-status');
    const linhas = [...document.querySelectorAll('[data-pedido]')];
    if (busca && filtro) {
        document.querySelector('[data-filtros]').hidden = false;
        const tabela = document.querySelector('.tabela-rolagem');
        const vazio = document.getElementById('pedidos-sem-resultado');
        const contagem = document.getElementById('contagem-pedidos');
        function filtrarPedidos() {
            const termo = busca.value.trim().replace(/^#\s*/, '').toLocaleLowerCase('pt-BR');
            let visiveis = 0;
            linhas.forEach(linha => {
                const corresponde = linha.dataset.id.toLocaleLowerCase('pt-BR').includes(termo)
                    && (filtro.value === 'todos' || linha.dataset.status === filtro.value);
                linha.hidden = !corresponde;
                if (corresponde) visiveis += 1;
            });
            tabela.hidden = visiveis === 0;
            vazio.hidden = visiveis !== 0;
            contagem.textContent = `${visiveis} de ${linhas.length} ${linhas.length === 1 ? 'pedido' : 'pedidos'}`;
        }
        busca.addEventListener('input', filtrarPedidos);
        filtro.addEventListener('change', filtrarPedidos);
        document.getElementById('limpar-filtros').addEventListener('click', () => {
            busca.value = '';
            filtro.value = 'todos';
            filtrarPedidos();
            busca.focus();
        });
    }

    document.querySelectorAll('.formulario').forEach(formulario => {
        const botao = formulario.querySelector('button[type="submit"]');
        if (!botao) return;
        const textoOriginal = botao.textContent;
        formulario.addEventListener('submit', evento => {
            if (evento.defaultPrevented) return;
            if (formulario.dataset.enviando === 'true') {
                evento.preventDefault();
                return;
            }
            formulario.dataset.enviando = 'true';
            // O fragmento não vai no POST; ajuda a retornar à seção usada após o redirect.
            const secao = formulario.closest('[data-secao-perfil]')?.id;
            if (secao) {
                try { sessionStorage.setItem('personaliza-axe-secao-perfil', secao); } catch (_) { /* Navegação funciona sem armazenamento. */ }
            }
            botao.disabled = true;
            botao.textContent = botao.dataset.textoEnviando || 'Enviando...';
        });
        window.addEventListener('pageshow', () => {
            delete formulario.dataset.enviando;
            botao.textContent = textoOriginal;
            botao.disabled = formulario === formularioDados
                ? ![...formulario.querySelectorAll('input[name]:not([type="hidden"])')].some(campo => campo.value !== campo.defaultValue)
                : false;
        });
    });

    // Guarda só o nome da seção, nunca senhas ou dados pessoais.
    try {
        const retorno = sessionStorage.getItem('personaliza-axe-secao-perfil');
        sessionStorage.removeItem('personaliza-axe-secao-perfil');
        if (!location.hash && porId.has(retorno)) {
            history.replaceState(null, '', `${location.pathname}${location.search}#${retorno}`);
            mostrarSecao(retorno);
        }
    } catch (_) { /* Armazenamento indisponível: seção inicial permanece acessível. */ }
})();
