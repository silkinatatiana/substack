const viewer = document.querySelector('#image-viewer');
const image = viewer.querySelector('.viewer-image');
const previous = viewer.querySelector('.viewer-prev');
const next = viewer.querySelector('.viewer-next');
const close = viewer.querySelector('.viewer-close');

let pictures = [];
let currentIndex = 0;

function showPicture(index) {
    currentIndex = (index + pictures.length) % pictures.length;
    image.src = pictures[currentIndex].href;

    previous.hidden = pictures.length < 2;
    next.hidden = pictures.length < 2;
}

document.querySelectorAll('.chat-message-images').forEach((gallery) => {
    gallery.addEventListener('click', (event) => {
        const link = event.target.closest('a');
        if (!link || !gallery.contains(link)) return;

        // Сохраняем открытие ссылки через Cmd/Ctrl + клик.
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;

        event.preventDefault();

        pictures = Array.from(gallery.querySelectorAll('a'));
        showPicture(pictures.indexOf(link));
        viewer.showModal();
    });
});

previous.addEventListener('click', () => showPicture(currentIndex - 1));
next.addEventListener('click', () => showPicture(currentIndex + 1));
close.addEventListener('click', () => viewer.close());

viewer.addEventListener('click', (event) => {
    if (event.target === viewer) viewer.close();
});

viewer.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
        event.preventDefault();
        showPicture(currentIndex + (event.key === 'ArrowRight' ? 1 : -1));
    }
});