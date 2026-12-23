(() => {
//Создается Immediately Invoked Function Expression (IIFE). Это изолирует весь код внутри, чтобы переменные не засоряли
// глобальную область видимости
    const container = document.getElementById('notification-toasts');
    if (!container) return;
//    Ищет контейнер в HTML, куда будут добавляться всплывающие уведомления.
//Если контейнера нет на странице, скрипт прекращает выполнение (защита от ошибок на страницах, где уведомления не нужны).

    const csrfToken = container.querySelector('[name=csrfmiddlewaretoken]').value;
    const seen = new Set();
//    объект Set для хранения ID уже показанных или обработанных уведомлений. Это нужно, чтобы не показывать одно и то же уведомление дважды, если оно придет повторно.
    const counter = document.getElementById('notification-unread-count');
    let countRequest = 0; //счетчик для защиты от "гонок условий" (race conditions). Каждый новый запрос увеличивает этот счетчик

    async function refreshUnreadCount() {
        if (!counter) return;
        const requestId = ++countRequest; // Увеличивает глобальный счетчик запросов и сохраняет текущее значение в локальную переменную requestId
        try {
            const response = await fetch(counter.dataset.url, { //GET-запрос к URL, указанному в атрибуте data-url элемента счетчика
                credentials: 'same-origin', //отправляет куки (необходимо для аутентификации)
                cache: 'no-store', //запрещает браузеру кэшировать ответ, чтобы всегда получать актуальные данные.
                headers: { 'Accept': 'application/json' },
            });
            if (!response.ok || response.redirected) return; //Если пока ждали ответ, был отправлен новый запрос, старый ответ игнорируется.
            const { unread_count } = await response.json();
            if (requestId !== countRequest || !Number.isInteger(unread_count) || unread_count < 0) return;
            counter.textContent = unread_count > 99 ? '99+' : String(unread_count);
            counter.setAttribute('aria-label', `Непрочитанных уведомлений: ${unread_count}`);
            counter.hidden = unread_count === 0;
        } catch {
            // Keep the last confirmed count if the network is unavailable.
        }
    }

    document.addEventListener('notification.read', refreshUnreadCount);
    document.addEventListener('notification.created', refreshUnreadCount);
    window.addEventListener('focus', refreshUnreadCount); //Когда пользователь возвращается на вкладку браузера, счетчик обновляется (чтобы синхронизироваться с другими вкладками).
    window.addEventListener('pageshow', event => {
        if (event.persisted) refreshUnreadCount();
    });//обытие pageshow с флагом persisted срабатывает, когда страница загружается из кэша браузера (кнопка "Назад"). В этом случае нужно принудительно обновить данные.
    refreshUnreadCount();

    function showToast(notification) { //Функция показа уведомления
        const destination = new URL(notification.link_to, location.origin); //Создает объекты URL.
        const readUrl = new URL(notification.read_url, location.origin);
        if (destination.origin !== location.origin || readUrl.origin !== location.origin) return;

        //Создает основной блок уведомления.
        const toast = document.createElement('div');
        toast.className = 'notification-toast';

        //Кнопка, которая служит ссылкой для перехода к уведомлению.
        const open = document.createElement('button');
        open.type = 'button';
        open.className = 'notification-toast-open';

        //Создает заголовок и текст сообщения.
        const title = document.createElement('strong');
        title.textContent = 'Новое уведомление';

        const message = document.createElement('span');
        message.textContent = notification.text;
        message.setAttribute('role', 'status');

        //Добавляет подсказку и собирает содержимое кнопки "Открыть".
        const hint = document.createElement('small');
        hint.textContent = 'Перейти →';
        open.append(title, message, hint);

        const close = document.createElement('button');
        close.type = 'button';
        close.className = 'notification-toast-close';
        close.textContent = '×';
        close.setAttribute('aria-label', 'Закрыть уведомление');

        let timer;
        let pending = false; //флаг, указывающий, идет ли сейчас процесс отметки "прочитано"
        function dismiss() { //Функция удаления тоста из DOM.
            clearTimeout(timer);
            toast.remove();
        }
        function scheduleDismiss() {
            clearTimeout(timer);
            if (!pending && !toast.matches(':hover, :focus-within')) {//запускает таймер на 8 секунд, но только если:
                                                                    //Не идет процесс сохранения (!pending).
                                                                    //Мышь не наведена на тост и фокус не внутри него.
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

        open.addEventListener('click', async () => { //При клике на тост:
                                                    //Блокируем повторные клики.
                                                    //Отключаем кнопку, чтобы пользователь видел, что действие выполняется.
            if (pending) return;
            pending = true;
            clearTimeout(timer);
            open.disabled = true;
            close.disabled = true;
            try {
                const response = await fetch(readUrl, { //Отправляет POST-запрос на сервер, чтобы отметить уведомление как прочитанное.
                    method: 'POST',
                    credentials: 'same-origin',
                    headers: { 'X-CSRFToken': csrfToken, 'Accept': 'application/json' },
                });
                if (!response.ok || response.redirected) throw new Error('Request failed');
                const result = await response.json();
                if (result.is_read !== true) throw new Error('Update not confirmed');
                document.dispatchEvent(new CustomEvent('notification.read', { detail: [notification.id] }));//Генерирует событие notification.read (чтобы обновился общий счетчик)
                dismiss(); //Удаляет тост.
                window.location.assign(destination.href); //Перенаправляет пользователя на страницу уведомления.
            } catch {
                hint.textContent = 'Не удалось отметить прочитанным. Попробуйте ещё раз.';
                pending = false;
                open.disabled = false;
                close.disabled = false;
            }
        });

        toast.append(open, close);//Добавляет кнопки в тост.
        container.prepend(toast); //prepend: добавляет новый тост в начало контейнера (новые сверху).
        scheduleDismiss(); //Запускает таймер авто-скрытия.
    }

    const scheme = location.protocol === 'https:' ? 'wss' : 'ws'; // Определяет протокол
    const socket = new WebSocket(`${scheme}://${location.host}/ws/notifications/`); // Открывает постоянное соединение с сервером по адресу /ws/notifications/.

    socket.addEventListener('open', refreshUnreadCount); // Как только соединение установлено, сразу обновляем счетчик (синхронизируемся с сервером).
    socket.addEventListener('message', event => { //Получает сообщение от сервера и пытается распарсить JSON. Если не получилось — игнорируем.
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
        if (!notification.is_read) showToast(notification); // Генерирует событие notification.created
    });
})();
