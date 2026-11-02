(() => {
    const form = document.getElementById('notification-form');
    const filters = [...document.querySelectorAll('[data-filter]')];
    if (!form) return;
    const items = [...form.querySelectorAll('.notification-item')];
    const apply = document.getElementById('notification-apply');
    const selectAll = document.getElementById('notification-select-all');
    const feedback = document.getElementById('notification-feedback');
    let filter = 'all';
    let busy = false;
    const checkbox = item => item.querySelector('.notification-checkbox');
    const isRead = item => item.dataset.isRead === 'true';
    const changed = () => items.filter(item => checkbox(item).checked !== isRead(item));

    function refresh() {
        let visible = 0;
        items.forEach(item => {
            item.hidden = filter !== 'all' && isRead(item) !== (filter === 'read');
            if (!item.hidden) visible++;
            checkbox(item).disabled = busy;
        });
        apply.disabled = busy || changed().length === 0;
        selectAll.disabled = busy || visible === 0;
        document.getElementById('notification-changes').textContent = changed().length
            ? `Изменений: ${changed().length}` : '';
        document.getElementById('notification-empty-filter').hidden = visible !== 0;
    }

    function setRead(item, read) {
        item.dataset.isRead = String(read);
        checkbox(item).checked = read;
        item.classList.toggle('unread', !read);
        const status = item.querySelector('.notification-read-status');
        status.textContent = read ? '✓' : '●';
        status.setAttribute('aria-label', read ? 'Прочитано' : 'Не прочитано');
        status.title = read ? 'Прочитано' : 'Не прочитано';
    }

    async function request(url, body) {
        const response = await fetch(url, {
            method: 'POST', credentials: 'same-origin', keepalive: true,
            headers: {
                'X-CSRFToken': form.querySelector('[name=csrfmiddlewaretoken]').value,
                'Accept': 'application/json', 'Content-Type': 'application/json',
            },
            body: JSON.stringify(body),
        });
        if (!response.ok || response.redirected) throw new Error('Request failed');
        return response.json();
    }

    function showFeedback(message) {
        feedback.textContent = message;
        feedback.hidden = false;
    }

    filters.forEach(button => button.addEventListener('click', () => {
        filter = button.dataset.filter;
        filters.forEach(control => control.setAttribute('aria-pressed', String(control === button)));
        refresh();
    }));
    form.addEventListener('change', refresh);
    selectAll.addEventListener('click', () => {
        items.filter(item => !item.hidden).forEach(item => { checkbox(item).checked = true; });
        refresh();
    });
    form.addEventListener('submit', async event => {
        event.preventDefault();
        const changes = changed().map(item => ({ id: item.dataset.notificationId, is_read: checkbox(item).checked }));
        if (busy || !changes.length) return;
        busy = true;
        feedback.hidden = true;
        refresh();
        try {
            const result = await request(form.action, { updates: changes });
            if (result.success !== true) throw new Error('Update not confirmed');
            changes.forEach(update => setRead(items.find(item => item.dataset.notificationId === update.id), update.is_read));
            showFeedback('Изменения сохранены.');
        } catch {
            showFeedback('Не удалось сохранить изменения. Ваши отметки сохранены на странице — попробуйте применить ещё раз.');
        } finally {
            busy = false;
            refresh();
        }
    });

    // Opening a notification still marks it as read, independently of bulk edits.
    async function openNotification(event) {
        if (event.type === 'auxclick' && event.button !== 1) return;
        const link = event.target.closest('.notification-link');
        if (!link || busy) return;
        const item = link.closest('.notification-item');
        if (isRead(item)) return;
        busy = true;
        refresh();
        try {
            const result = await request(item.dataset.readUrl, {});
            if (result.is_read !== true) throw new Error('Update not confirmed');
            setRead(item, true);
        } catch {
            showFeedback('Не удалось отметить открытое уведомление прочитанным. Поставьте галочку и нажмите «Применить».');
        } finally {
            busy = false;
            refresh();
        }
    }
    form.addEventListener('click', openNotification);
    form.addEventListener('auxclick', openNotification);
    refresh();
})();
