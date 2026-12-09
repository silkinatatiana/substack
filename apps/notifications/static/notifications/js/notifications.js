(() => {
    const form = document.getElementById('notification-form');
    const filters = [...document.querySelectorAll('[data-filter]')];
    if (!form) return;
    const items = [...form.querySelectorAll('.notification-item')];
    const apply = document.getElementById('notification-apply');
    const select = document.getElementById('notification-select');
    const selectAll = document.getElementById('notification-select-all');
    const feedback = document.getElementById('notification-feedback');
    const list = document.getElementById('notification-list');
    const template = document.getElementById('notification-item-template');
    const emptyState = document.getElementById('notification-empty-filter');
    let filter = 'all';
    let busy = false;
    let selecting = false;
    const checkbox = item => item.querySelector('.notification-checkbox');
    const isRead = item => item.dataset.isRead === 'true';
    const selectable = () => items.filter(item => !item.hidden && filter !== 'read');
    const selected = () => items.filter(item => !item.hidden && checkbox(item).checked);

    function refresh() {
        let visible = 0;
        items.forEach(item => {
            item.hidden = filter !== 'all' && isRead(item) !== (filter === 'read');
            if (!item.hidden) visible++;
            checkbox(item).hidden = !selecting || filter === 'read';
            checkbox(item).disabled = busy || !selecting || filter === 'read';
        });
        apply.disabled = busy || selected().length === 0;
        select.disabled = busy || selectable().length === 0;
        select.setAttribute('aria-pressed', String(selecting));
        selectAll.disabled = busy || selectable().length === 0;
        document.getElementById('notification-changes').textContent = selected().length
            ? `Выбрано: ${selected().length}` : '';
        emptyState.hidden = visible !== 0;
        emptyState.textContent = items.length ? 'В этом фильтре нет уведомлений.' : 'Нет уведомлений.';
    }

    function setRead(item, read) {
        item.dataset.isRead = String(read);
        checkbox(item).checked = false;
        item.classList.toggle('unread', !read);
        const status = item.querySelector('.notification-read-status');
        status.textContent = read ? '' : '●';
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
        items.forEach(item => { checkbox(item).checked = false; });
        feedback.hidden = true;
        filters.forEach(control => control.setAttribute('aria-pressed', String(control === button)));
        refresh();
    }));
    form.addEventListener('change', () => {
        feedback.hidden = true;
        refresh();
    });
    select.addEventListener('click', () => {
        if (busy) return;
        selecting = !selecting;
        if (!selecting) items.forEach(item => { checkbox(item).checked = false; });
        feedback.hidden = true;
        refresh();
    });
    selectAll.addEventListener('click', () => {
        if (busy) return;
        selecting = true;
        const visibleItems = selectable();
        const check = !visibleItems.every(item => checkbox(item).checked);
        visibleItems.forEach(item => { checkbox(item).checked = check; });
        feedback.hidden = true;
        refresh();
    });
    form.addEventListener('submit', async event => {
        event.preventDefault();
        const changes = selected().map(item => ({ id: item.dataset.notificationId, is_read: true }));
        if (busy || !changes.length) return;
        busy = true;
        feedback.hidden = true;
        refresh();
        try {
            const result = await request(form.action, { updates: changes });
            if (result.success !== true) throw new Error('Update not confirmed');
            changes.forEach(update => setRead(items.find(item => item.dataset.notificationId === update.id), update.is_read));
            document.dispatchEvent(new CustomEvent('notification.read', {
                detail: changes.map(update => update.id),
            }));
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
            document.dispatchEvent(new CustomEvent('notification.read', {
                detail: [item.dataset.notificationId],
            }));
        } catch {
            showFeedback('Не удалось отметить открытое уведомление прочитанным. Поставьте галочку и нажмите «Применить».');
        } finally {
            busy = false;
            refresh();
        }
    }
    form.addEventListener('click', openNotification);
    form.addEventListener('auxclick', openNotification);

    function addNotification(notification) {
        if (items.some(item => item.dataset.notificationId === notification.id)) return;

        const item = template.content.firstElementChild.cloneNode(true);
        item.dataset.notificationId = notification.id;
        item.dataset.readUrl = notification.read_url;
        item.querySelector('.notification-link').href = notification.link_to;
        item.querySelector('.notification-text').textContent = notification.text;
        item.querySelector('.notification-meta').textContent = new Date(notification.created_at)
            .toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' });
        const input = checkbox(item);
        input.value = notification.id;
        input.setAttribute('aria-label', `Выбрать уведомление: ${notification.text}`);
        setRead(item, notification.is_read);

        list.prepend(item);
        items.unshift(item);
        refresh();
    }

    document.addEventListener('notification.created', event => {
        addNotification(event.detail);
    });
    document.addEventListener('notification.read', event => {
        const ids = new Set(event.detail);
        items.forEach(item => {
            if (ids.has(item.dataset.notificationId)) setRead(item, true);
        });
        refresh();
    });
    refresh();
})();
