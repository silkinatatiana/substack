(() => {
    const container = document.getElementById('notification-toasts');
    if (!container) return;

    const csrfToken = container.querySelector('[name=csrfmiddlewaretoken]').value;
    const seen = new Set();
    const counter = document.getElementById('notification-unread-count');
    let countRequest = 0;

    async function refreshUnreadCount() {
        if (!counter) return;
        const requestId = ++countRequest;
        try {
            const response = await fetch(counter.dataset.url, {
                credentials: 'same-origin',
                cache: 'no-store',
                headers: { 'Accept': 'application/json' },
            });
            if (!response.ok || response.redirected) return;
            const { unread_count } = await response.json();
            if (requestId !== countRequest || !Number.isInteger(unread_count) || unread_count < 0) return;
            counter.textContent = String(unread_count);
            counter.setAttribute('aria-label', `Непрочитанных уведомлений: ${unread_count}`);
            counter.hidden = unread_count === 0;
        } catch {
            // Keep the last confirmed count if the network is unavailable.
        }
    }

    document.addEventListener('notification.read', refreshUnreadCount);
    document.addEventListener('notification.created', refreshUnreadCount);
    window.addEventListener('focus', refreshUnreadCount);
    window.addEventListener('pageshow', event => {
        if (event.persisted) refreshUnreadCount();
    });
    refreshUnreadCount();

    function showToast(notification) {
        const destination = new URL(notification.link_to, location.origin);
        const readUrl = new URL(notification.read_url, location.origin);
        if (destination.origin !== location.origin || readUrl.origin !== location.origin) return;

        const toast = document.createElement('div');
        toast.className = 'notification-toast';

        const open = document.createElement('button');
        open.type = 'button';
        open.className = 'notification-toast-open';

        const title = document.createElement('strong');
        title.textContent = 'Новое уведомление';

        const message = document.createElement('span');
        message.textContent = notification.text;
        message.setAttribute('role', 'status');

        const hint = document.createElement('small');
        hint.textContent = 'Перейти →';
        open.append(title, message, hint);

        const close = document.createElement('button');
        close.type = 'button';
        close.className = 'notification-toast-close';
        close.textContent = '×';
        close.setAttribute('aria-label', 'Закрыть уведомление');

        let timer;
        let pending = false;
        function dismiss() {
            clearTimeout(timer);
            toast.remove();
        }
        function scheduleDismiss() {
            clearTimeout(timer);
            if (!pending && !toast.matches(':hover, :focus-within')) {
                timer = setTimeout(dismiss, 8000);
            }
        }

        close.addEventListener('click', dismiss);
        toast.addEventListener('mouseenter', () => clearTimeout(timer));
        toast.addEventListener('mouseleave', scheduleDismiss);
        toast.addEventListener('focusin', () => clearTimeout(timer));
        toast.addEventListener('focusout', () => {
            setTimeout(scheduleDismiss, 0);
        });

        open.addEventListener('click', async () => {
            if (pending) return;
            pending = true;
            clearTimeout(timer);
            open.disabled = true;
            close.disabled = true;
            try {
                const response = await fetch(readUrl, {
                    method: 'POST',
                    credentials: 'same-origin',
                    headers: { 'X-CSRFToken': csrfToken, 'Accept': 'application/json' },
                });
                if (!response.ok || response.redirected) throw new Error('Request failed');
                const result = await response.json();
                if (result.is_read !== true) throw new Error('Update not confirmed');
                document.dispatchEvent(new CustomEvent('notification.read', { detail: [notification.id] }));
                dismiss();
                window.location.assign(destination.href);
            } catch {
                hint.textContent = 'Не удалось отметить прочитанным. Попробуйте ещё раз.';
                pending = false;
                open.disabled = false;
                close.disabled = false;
            }
        });

        toast.append(open, close);
        container.prepend(toast);
        scheduleDismiss();
    }

    const scheme = location.protocol === 'https:' ? 'wss' : 'ws';
    const socket = new WebSocket(`${scheme}://${location.host}/ws/notifications/`);

    socket.addEventListener('open', refreshUnreadCount);
    socket.addEventListener('message', event => {
        let message;
        try {
            message = JSON.parse(event.data);
        } catch {
            return;
        }
        if (message.type !== 'notification.created' || !message.notification) return;

        const notification = message.notification;
        if (seen.has(notification.id)) return;
        seen.add(notification.id);
        document.dispatchEvent(new CustomEvent('notification.created', { detail: notification }));
        if (!notification.is_read) showToast(notification);
    });
})();
