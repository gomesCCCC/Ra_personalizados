(() => {
    'use strict';
    const cadastro = document.getElementById('form-cadastro');
    const validadores = [];
    function validarCampo(campo, mensagem) {
        if (!campo) return;
        const validar = () => campo.setCustomValidity(mensagem(campo.value));
        campo.addEventListener('input', validar);
        campo.addEventListener('change', validar);
        validar();
        validadores.push(validar);
    }
    if (cadastro) {
        // Não alteramos a senha nem os valores do seletor de bairro.
        cadastro.querySelectorAll('input[required]:not([type="password"]):not([type="hidden"])')
            .forEach(campo => validarCampo(campo, valor =>
                valor && !valor.trim() ? 'Preencha este campo sem usar apenas espaços.' : ''));

        const cep = cadastro.querySelector('[name="cep"]');
        validarCampo(cep, valor => !valor || /^\d{5}-?\d{3}$/.test(valor.trim())
            ? '' : 'Informe um CEP com 8 números.');
        cep?.addEventListener('blur', () => {
            const numeros = cep.value.replace(/\D/g, '');
            if (/^\d{5}-?\d{3}$/.test(cep.value.trim())) {
                cep.value = numeros.slice(0, 5) + '-' + numeros.slice(5);
                cep.dispatchEvent(new Event('input', { bubbles: true }));
            }
        });

        validarCampo(cadastro.querySelector('[name="telefone"]'), valor => {
            if (!valor) return '';
            if (!/^[+\d\s().-]+$/.test(valor)) return 'Informe um telefone com DDD.';
            let numeros = valor.replace(/\D/g, '');
            if (numeros.startsWith('55') && [12, 13].includes(numeros.length)) {
                numeros = numeros.slice(2);
            }
            return [10, 11].includes(numeros.length) ? '' : 'Informe um telefone com DDD (10 ou 11 números).';
        });
    }


    if (!cadastro) return;
    cadastro.addEventListener('submit', () => validadores.forEach(validar => validar()));
    window.addEventListener('pageshow', () => validadores.forEach(validar => validar()));
    window.Loja.protegerFormulario(cadastro, 'Criando sua conta…');
})();
