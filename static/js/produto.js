(() => {
    'use strict';
    document.querySelectorAll('.produto-compra form').forEach(form => {
        window.Loja.protegerFormulario(form, 'Adicionando ao carrinho…');
    });
})();
