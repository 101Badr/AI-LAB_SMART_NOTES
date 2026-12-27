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

document.querySelectorAll('[data-copy]').forEach(button => {
    button.hidden = false;
    button.onclick = async () => {
        const target = document.getElementById(button.dataset.copy);
        try {
            await navigator.clipboard.writeText(target.innerText);
            button.textContent = 'Copied';
        } catch {
            window.getSelection().selectAllChildren(target);
            button.textContent = 'Selected · use Copy';
        }
        setTimeout(() => button.textContent = 'Copy', 2400);
    };
});
