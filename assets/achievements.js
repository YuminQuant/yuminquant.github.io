(() => {
  const viewer = document.querySelector('.honors dialog');
  if (!viewer?.showModal) return;
  const links = [...document.querySelectorAll('[data-proof]')];
  const image = viewer.querySelector('img');
  let current = 0;

  function display(index) {
    current = (index + links.length) % links.length;
    const link = links[current];
    image.alt = link.classList.contains('award')
      ? link.innerText.replace('View certificate ↗', '').trim()
      : link.closest('li').querySelector('h3').textContent;
    image.src = link.href;
    viewer.querySelector('a').href = link.href;
    viewer.querySelector('span').textContent = (current + 1) + ' / ' + links.length;
  }

  links.forEach((link, index) => link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    display(index);
    viewer.showModal();
  }));
  viewer.querySelectorAll('[data-step]').forEach(button => {
    button.addEventListener('click', () => display(current + Number(button.dataset.step)));
  });
  viewer.querySelector('[data-close]').addEventListener('click', () => viewer.close());
  viewer.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') display(current - 1);
    if (event.key === 'ArrowRight') display(current + 1);
  });
  viewer.addEventListener('click', event => {
    if (event.target !== viewer) return;
    const box = viewer.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) viewer.close();
  });
})();
