document.querySelectorAll('[data-example]').forEach(button => {
    button.onclick = () => {
        const field = document.querySelector('#question');
        field.value = button.textContent;
        field.focus();
    };
});
document.querySelectorAll('[data-ai]').forEach(form => {
    form.onsubmit = event => {
        if (form.ariaBusy === 'true') return event.preventDefault();
        form.ariaBusy = 'true';
        const button = form.querySelector('button');
        button.disabled = true;
        button.dataset.label = button.textContent;
        button.textContent = 'Working…';
    };
});
window.addEventListener('pageshow', () => {
    document.querySelectorAll('[data-label]').forEach(button => {
        button.form.ariaBusy = 'false';
        button.disabled = false;
        button.textContent = button.dataset.label;
    });
});
