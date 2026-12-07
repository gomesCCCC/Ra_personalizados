(() => {
    'use strict';
    const menus = [...document.querySelectorAll('.menu-flutuante')];
    const fecharOutros = atual => menus.forEach(menu => {
        if (menu !== atual) menu.open = false;
    });

    document.addEventListener('click', evento => {
        const alvo = evento.target instanceof Element ? evento.target : null;
        if (!alvo) return;
        if (alvo.closest('[data-abrir-login]')) {
            const login = document.getElementById('login-menu');
            if (login) {
                evento.preventDefault();
                fecharOutros(login);
                login.open = true;
                login.querySelector('input:not([type="hidden"])')?.focus();
            }
            return;
        }
        const atual = alvo.closest('.menu-flutuante');
        fecharOutros(atual);
    });
    menus.forEach(menu => menu.addEventListener('toggle', () => {
        if (menu.open) fecharOutros(menu);
    }));
    document.addEventListener('keydown', evento => {
        if (evento.key !== 'Escape') return;
        const aberto = menus.find(menu => menu.open);
        fecharOutros(null);
        aberto?.querySelector('summary')?.focus();
    });

    const registrados = new WeakSet();
    const pendentes = new Map();
    function protegerFormulario(form, mensagem = 'Enviando…') {
        if (!form || registrados.has(form)) return;
        registrados.add(form);
        const status = document.createElement('p');
        status.className = 'form-status';
        status.setAttribute('role', 'status');
        status.hidden = true;
        form.append(status);

        form.addEventListener('submit', evento => {
            if (pendentes.has(form)) {
                evento.preventDefault();
                return;
            }
            if (evento.defaultPrevented) return;
            if (!form.reportValidity()) {
                evento.preventDefault();
                return;
            }
            queueMicrotask(() => {
                if (evento.defaultPrevented || pendentes.has(form)) return;
                const botoes = [...form.elements].filter(campo =>
                    (campo instanceof HTMLButtonElement || campo instanceof HTMLInputElement)
                    && campo.type === 'submit' && !campo.disabled && !campo.name);
                pendentes.set(form, { botoes, status, busy: form.getAttribute('aria-busy') });
                botoes.forEach(botao => { botao.disabled = true; });
                form.setAttribute('aria-busy', 'true');
                status.textContent = mensagem;
                status.hidden = false;
            });
        });
    }
    window.addEventListener('pageshow', () => {
        pendentes.forEach(({ botoes, status, busy }, form) => {
            botoes.forEach(botao => { botao.disabled = false; });
            if (busy === null) form.removeAttribute('aria-busy');
            else form.setAttribute('aria-busy', busy);
            status.hidden = true;
            status.textContent = '';
        });
        pendentes.clear();
    });

    window.Loja = Object.freeze({ protegerFormulario });
    document.querySelectorAll('.login-form').forEach(form => protegerFormulario(form));
})();
