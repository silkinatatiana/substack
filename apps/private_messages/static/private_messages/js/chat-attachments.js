document.querySelectorAll('.chat-attachments').forEach((attachments) => {
    const input = attachments.querySelector('input[type="file"]');
    const status = attachments.querySelector('.chat-attachment-status');
    const previews = attachments.querySelector('.chat-attachment-previews');
    const notice = attachments.querySelector('.chat-attachment-notice');
    const maxFiles = Number(input.dataset.maxFiles);
    const hint = status.textContent;
    let selectedFiles = Array.from(input.files);
    let previewUrls = [];

    const syncFiles = () => {
        const transfer = new DataTransfer();
        selectedFiles.forEach((file) => transfer.items.add(file));
        input.files = transfer.files;
    };

    const updatePreviews = () => {
        previews.replaceChildren();
        previewUrls.forEach((url) => URL.revokeObjectURL(url));
        previewUrls = [];

        status.textContent = hint;
        status.hidden = selectedFiles.length > 0;

        selectedFiles.forEach((file, index) => {
            const thumbnail = document.createElement('div');
            thumbnail.className = 'chat-attachment-preview';
            thumbnail.setAttribute('role', 'listitem');
            thumbnail.title = file.name;

            if (file.type.startsWith('image/')) {
                const image = document.createElement('img');
                const url = URL.createObjectURL(file);
                previewUrls.push(url);
                image.src = url;
                image.alt = file.name;
                image.decoding = 'async';
                thumbnail.append(image);
            } else {
                thumbnail.textContent = file.name;
            }

            const remove = document.createElement('button');
            remove.type = 'button';
            remove.className = 'chat-attachment-remove';
            remove.innerHTML = '<svg viewBox="0 0 16 16" fill="none" aria-hidden="true" focusable="false"><path d="m5 5 6 6M11 5l-6 6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>';
            remove.setAttribute('aria-label', `Удалить ${file.name}`);
            remove.addEventListener('click', () => {
                selectedFiles.splice(index, 1);
                notice.hidden = true;
                notice.textContent = '';
                syncFiles();
                updatePreviews();
                const next = previews.children[Math.min(index, selectedFiles.length - 1)];
                if (next) {
                    next.querySelector('button').focus();
                } else {
                    input.focus();
                }
            });
            thumbnail.append(remove);
            previews.append(thumbnail);
        });

        previews.hidden = previews.childElementCount === 0;
    };

    input.addEventListener('change', () => {
        let exceedsLimit = false;
        Array.from(input.files).forEach((file) => {
            const alreadySelected = selectedFiles.some((selected) => (
                selected.name === file.name
                && selected.size === file.size
                && selected.lastModified === file.lastModified
                && selected.type === file.type
            ));
            if (alreadySelected) return;
            if (selectedFiles.length >= maxFiles) {
                exceedsLimit = true;
                return;
            }
            selectedFiles.push(file);
        });
        notice.textContent = exceedsLimit
            ? `Можно прикрепить не более ${maxFiles} изображений к сообщению. Лишние файлы не добавлены.`
            : '';
        notice.hidden = !exceedsLimit;
        syncFiles();
        updatePreviews();
    });
    input.addEventListener('cancel', syncFiles);
    input.form.addEventListener('reset', () => queueMicrotask(() => {
        selectedFiles = Array.from(input.files);
        notice.hidden = true;
        notice.textContent = '';
        updatePreviews();
    }));
    updatePreviews();
});
