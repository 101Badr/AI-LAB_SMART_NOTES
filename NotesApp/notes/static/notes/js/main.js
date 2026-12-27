document.querySelectorAll('[data-example]').forEach(button => {
    button.onclick = event => {
        event.preventDefault();
        const field = document.querySelector('#question');
        field.value = button.textContent;
        field.focus();
    };
});
document.querySelectorAll('[data-ai]').forEach(form => {
    form.onsubmit = event => {
        if (document.querySelector('[data-ai][aria-busy="true"]')) return event.preventDefault();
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
    button.setAttribute('aria-live', 'polite');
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

const menu = document.querySelector('#menu');
menu.hidden = false;
menu.onclick = () => {
    menu.ariaExpanded = String(menu.ariaExpanded !== 'true');
};
const editor = document.querySelector('#id_body');
if (editor) {
    const count = () => {
        const words = editor.value.match(/\S+/g)?.length || 0;
        document.querySelector('#counter').textContent =
            words + ' words · ' + Array.from(editor.value).length + ' characters';
    };
    editor.oninput = count;
    count();
}

document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.ariaExpanded === 'true') {
        menu.ariaExpanded = 'false';
        menu.focus();
    }
});
window.addEventListener('pageshow', () => {
    const error = document.querySelector('.message.error');
    if (error && location.hash) error.scrollIntoView({block: 'center'});
});
