(() => {
    'use strict';
    const form = document.getElementById('form-checkout');
    if (!form) return;
    window.Loja.protegerFormulario(form, 'Abrindo o pagamento…');
})();
